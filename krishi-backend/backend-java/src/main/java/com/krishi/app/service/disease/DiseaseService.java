package com.krishi.app.service.disease;

import java.nio.charset.StandardCharsets;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.Base64;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

import com.krishi.app.model.Crop;
import com.krishi.app.model.DiseasePrediction;
import com.krishi.app.repository.CropRepository;
import com.krishi.app.repository.DiseasePredictionRepository;

@Service
public class DiseaseService {

    @Autowired
    private DiseasePredictionRepository diseasePredictionRepository;

    @Autowired
    private CropRepository cropRepository;

    @Autowired
    private RestTemplate restTemplate;

    private static final String ML_SERVICE_URL = "http://ml-service:8000";

    public ResponseEntity<?> predictDisease(MultipartFile image, Long cropId) {
        try {
            // Validate image
            if (image.isEmpty()) {
                return ResponseEntity.badRequest().body(Map.of("error", "Image file is required"));
            }

            Map<String, Object> request = new HashMap<>();
            request.put("image_data", Base64.getEncoder().encodeToString(image.getBytes()));

            Optional<Crop> cropOpt = Optional.empty();
            if (cropId != null) {
                cropOpt = cropRepository.findById(cropId);
            }

            cropOpt.ifPresent(crop -> {
                try {
                    if (crop.getFarmer() != null) {
                        Map<String, Object> location = new HashMap<>();
                        location.put("latitude", crop.getFarmer().getLatitude());
                        location.put("longitude", crop.getFarmer().getLongitude());
                        request.put("location", location);
                    }
                } catch (Exception ignored) {
                }
            });

            Map<String, Object> mlResponse = restTemplate.postForObject(
                    ML_SERVICE_URL + "/disease/detect",
                    request,
                    Map.class);
            if (mlResponse == null) {
                return ResponseEntity.internalServerError().body(Map.of("error", "ML service returned empty response"));
            }

            String diseaseName = firstText(mlResponse, "Unknown", "disease_name", "diseaseName");
            double confidence = firstDouble(mlResponse, 0.0, "confidence");
            String severity = firstText(mlResponse, "unknown", "severity");
            String treatmentText = joinText(firstObject(mlResponse, "remedies", "treatment_recommendations", "treatment"));
            String precautionsText = joinText(firstObject(mlResponse, "precautions", "preventive_measures"));
            String aiAdvice = firstText(mlResponse, "", "ai_advice");

            // Save prediction to database
            DiseasePrediction prediction = new DiseasePrediction();
            prediction.setDiseaseName(diseaseName);
            prediction.setConfidence(confidence);
            prediction.setSymptoms(precautionsText.isEmpty() ? severity : precautionsText);
            prediction.setTreatment(treatmentText.isEmpty() ? aiAdvice : treatmentText);
            prediction.setImagePath("uploaded_images/" + safeFilename(image.getOriginalFilename()));
            prediction.setPredictedAt(LocalDateTime.now());
            cropOpt.ifPresent(prediction::setCrop);

            DiseasePrediction savedPrediction = diseasePredictionRepository.save(prediction);

            Map<String, Object> response = new HashMap<>();
            response.put("id", savedPrediction.getId());
            response.put("crop_id", cropId);
            response.put("disease_name", diseaseName);
            response.put("confidence", confidence);
            response.put("severity", severity);
            response.put("disease_detected", firstBoolean(mlResponse, true, "disease_detected"));
            response.put("affected_area_percentage", firstDouble(mlResponse, 0.0, "affected_area_percentage"));
            response.put("treatment_recommendations", toStringList(firstObject(mlResponse, "remedies", "treatment_recommendations")));
            response.put("preventive_measures", toStringList(firstObject(mlResponse, "precautions", "preventive_measures")));
            response.put("ai_advice", aiAdvice);
            response.put("raw_ml_response", mlResponse);
            return ResponseEntity.ok(response);

        } catch (Exception e) {
            return ResponseEntity.internalServerError()
                    .body(Map.of("error", "Disease prediction failed: " + e.getMessage()));
        }
    }

    public ResponseEntity<?> getDiseasePredictions(Long cropId, int limit) {
        try {
            List<DiseasePrediction> predictions;

            if (cropId != null) {
                predictions = diseasePredictionRepository.findByCropIdOrderByPredictedAtDesc(cropId);
            } else {
                predictions = diseasePredictionRepository.findTop10ByOrderByPredictedAtDesc();
            }

            return ResponseEntity.ok(Map.of("predictions", predictions));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to retrieve disease predictions"));
        }
    }

    public ResponseEntity<?> getDiseasePrediction(Long id) {
        try {
            Optional<DiseasePrediction> prediction = diseasePredictionRepository.findById(id);

            if (prediction.isEmpty()) {
                return ResponseEntity.notFound().build();
            }

            return ResponseEntity.ok(prediction.get());

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to retrieve disease prediction"));
        }
    }

    public ResponseEntity<?> analyzeDiseaseImage(Map<String, Object> request) {
        try {
            if (!request.containsKey("image_data")) {
                return ResponseEntity.badRequest()
                        .body(Map.of("error", "image_data is required as base64 encoded string"));
            }

            Map<String, Object> mlResponse = restTemplate.postForObject(
                    ML_SERVICE_URL + "/disease/detect",
                    request,
                    Map.class);
            if (mlResponse == null) {
                return ResponseEntity.internalServerError().body(Map.of("error", "ML service returned empty response"));
            }

            Map<String, Object> analysis = new HashMap<>();
            analysis.put("analysis", "Detailed disease analysis from ML pipeline");
            analysis.put("disease_name", firstText(mlResponse, "Unknown", "disease_name", "diseaseName"));
            analysis.put("severity", firstText(mlResponse, "unknown", "severity"));
            analysis.put("recommendations",
                    toStringList(firstObject(mlResponse, "remedies", "treatment_recommendations")));
            analysis.put("preventive_measures",
                    toStringList(firstObject(mlResponse, "precautions", "preventive_measures")));
            analysis.put("confidence", firstDouble(mlResponse, 0.0, "confidence"));
            analysis.put("ai_advice", firstText(mlResponse, "", "ai_advice"));
            analysis.put("raw_ml_response", mlResponse);

            return ResponseEntity.ok(analysis);

        } catch (Exception e) {
            return ResponseEntity.internalServerError()
                    .body(Map.of("error", "Failed to analyze disease image: " + e.getMessage()));
        }
    }

    public ResponseEntity<?> saveDiseaseResult(Map<String, Object> request) {
        try {
            String diseaseName = firstText(request, "Unknown", "disease_name", "diseaseName");
            double confidence = firstDouble(request, 0.0, "confidence");
            String severity = firstText(request, "unknown", "severity");
            String treatmentText = joinText(firstObject(request, "treatment_recommendations", "remedies"));
            String precautionsText = joinText(firstObject(request, "preventive_measures", "precautions"));
            String summary = firstText(request, "", "ai_advice");
            Long cropId = firstLong(request.get("crop_id"));

            Optional<Crop> cropOpt = Optional.empty();
            if (cropId != null) {
                cropOpt = cropRepository.findById(cropId);
            }

            DiseasePrediction prediction = new DiseasePrediction();
            prediction.setDiseaseName(diseaseName);
            prediction.setConfidence(confidence);
            prediction.setSymptoms(precautionsText.isEmpty() ? severity : precautionsText);
            prediction.setTreatment(treatmentText.isEmpty() ? summary : treatmentText);
            prediction.setImagePath(firstText(request, "app_upload", "image_path", "imagePath"));
            prediction.setPredictedAt(LocalDateTime.now());
            cropOpt.ifPresent(prediction::setCrop);

            DiseasePrediction saved = diseasePredictionRepository.save(prediction);

            Map<String, Object> response = new HashMap<>();
            response.put("success", true);
            response.put("id", saved.getId());
            response.put("disease_name", saved.getDiseaseName());
            response.put("confidence", saved.getConfidence());
            response.put("severity", severity);
            response.put("crop_id", cropId);
            response.put("message", "Disease result stored successfully");
            return ResponseEntity.ok(response);
        } catch (Exception e) {
            return ResponseEntity.internalServerError()
                    .body(Map.of("success", false, "error", "Failed to save disease result: " + e.getMessage()));
        }
    }

    private String safeFilename(String originalFilename) {
        if (originalFilename == null || originalFilename.trim().isEmpty()) {
            return "image_" + System.currentTimeMillis() + ".jpg";
        }
        return originalFilename.replaceAll("[^a-zA-Z0-9._-]", "_");
    }

    private String firstText(Map<String, Object> map, String fallback, String... keys) {
        for (String key : keys) {
            Object value = map.get(key);
            if (value != null) {
                String text = value.toString().trim();
                if (!text.isEmpty()) {
                    return text;
                }
            }
        }
        return fallback;
    }

    private double firstDouble(Map<String, Object> map, double fallback, String... keys) {
        for (String key : keys) {
            Object value = map.get(key);
            if (value instanceof Number) {
                return ((Number) value).doubleValue();
            }
            if (value instanceof String) {
                try {
                    return Double.parseDouble(((String) value).trim());
                } catch (NumberFormatException ignored) {
                }
            }
        }
        return fallback;
    }

    private Long firstLong(Object value) {
        if (value == null) {
            return null;
        }
        if (value instanceof Number) {
            return ((Number) value).longValue();
        }
        try {
            return Long.parseLong(value.toString().trim());
        } catch (Exception ignored) {
            return null;
        }
    }

    private boolean firstBoolean(Map<String, Object> map, boolean fallback, String... keys) {
        for (String key : keys) {
            Object value = map.get(key);
            if (value instanceof Boolean) {
                return (Boolean) value;
            }
            if (value instanceof String) {
                String text = ((String) value).trim().toLowerCase();
                if ("true".equals(text) || "false".equals(text)) {
                    return Boolean.parseBoolean(text);
                }
            }
        }
        return fallback;
    }

    private Object firstObject(Map<String, Object> map, String... keys) {
        for (String key : keys) {
            if (map.containsKey(key)) {
                return map.get(key);
            }
        }
        return null;
    }

    @SuppressWarnings("unchecked")
    private List<String> toStringList(Object value) {
        List<String> out = new ArrayList<>();
        if (value == null) {
            return out;
        }
        if (value instanceof List) {
            for (Object item : (List<Object>) value) {
                if (item != null && !item.toString().trim().isEmpty()) {
                    out.add(item.toString().trim());
                }
            }
            return out;
        }
        String text = value.toString().trim();
        if (!text.isEmpty()) {
            out.add(text);
        }
        return out;
    }

    private String joinText(Object value) {
        List<String> parts = toStringList(value);
        if (parts.isEmpty()) {
            return "";
        }
        StringBuilder sb = new StringBuilder();
        for (String part : parts) {
            if (sb.length() > 0) {
                sb.append("\n");
            }
            sb.append("- ").append(part);
        }
        return sb.toString();
    }
}
