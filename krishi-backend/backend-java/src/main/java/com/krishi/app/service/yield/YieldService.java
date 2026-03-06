package com.krishi.app.service.yield;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import com.krishi.app.model.Crop;
import com.krishi.app.model.YieldPrediction;
import com.krishi.app.repository.CropRepository;
import com.krishi.app.repository.YieldPredictionRepository;

@Service
public class YieldService {

    @Autowired
    private YieldPredictionRepository yieldPredictionRepository;

    @Autowired
    private CropRepository cropRepository;

    @Autowired
    private RestTemplate restTemplate;

    private static final String ML_SERVICE_URL = "http://ml-service:8000";

    public ResponseEntity<?> predictYield(Map<String, Object> predictionData) {
        try {
            Map<String, Object> payload = buildYieldPayload(predictionData);
            Optional<Crop> cropOpt = resolveCrop(predictionData);
            cropOpt.ifPresent(crop -> enrichPayloadFromCrop(payload, crop));

            Map<String, Object> mlResponse = restTemplate.postForObject(
                    ML_SERVICE_URL + "/yield/predict",
                    payload,
                    Map.class);
            if (mlResponse == null) {
                return ResponseEntity.internalServerError().body(Map.of("error", "ML service returned empty response"));
            }

            Map<String, Object> response = new HashMap<>();
            response.put("crop_id", cropOpt.map(Crop::getId).orElse(null));
            response.put("predicted_yield", firstDouble(mlResponse, 0.0, "predicted_yield", "predictedYield"));
            response.put("predictedYield", firstDouble(mlResponse, 0.0, "predicted_yield", "predictedYield"));
            response.put("yield_unit", firstText(mlResponse, "tons/hectare", "yield_unit", "yieldUnit", "unit"));
            response.put("unit", firstText(mlResponse, "tons/hectare", "yield_unit", "yieldUnit", "unit"));
            response.put("confidence", firstDouble(mlResponse, 0.75, "confidence"));
            response.put("factors", mlResponse.getOrDefault("factors", Map.of(
                    "temperature", payload.get("temperature"),
                    "humidity", payload.get("humidity"),
                    "rainfall", payload.get("rainfall"),
                    "soil_pH", payload.get("soil_pH"))));
            response.put("recommendations", joinText(mlResponse.get("recommendations")));
            response.put("raw_ml_response", mlResponse);

            return ResponseEntity.ok(response);

        } catch (Exception e) {
            return ResponseEntity.internalServerError()
                    .body(Map.of("error", "Yield prediction failed: " + e.getMessage()));
        }
    }

    public ResponseEntity<?> getYieldPredictions(Long cropId, int limit) {
        try {
            List<YieldPrediction> predictions;

            if (cropId != null) {
                predictions = yieldPredictionRepository.findByCropIdOrderByPredictedAtDesc(cropId);
            } else {
                predictions = yieldPredictionRepository.findTop10ByOrderByPredictedAtDesc();
            }

            return ResponseEntity.ok(Map.of("predictions", predictions));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to retrieve yield predictions"));
        }
    }

    public ResponseEntity<?> getYieldPrediction(Long id) {
        try {
            Optional<YieldPrediction> prediction = yieldPredictionRepository.findById(id);

            if (prediction.isEmpty()) {
                return ResponseEntity.notFound().build();
            }

            return ResponseEntity.ok(prediction.get());

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to retrieve yield prediction"));
        }
    }

    public ResponseEntity<?> recordYield(Map<String, Object> yieldData) {
        try {
            YieldPrediction prediction = new YieldPrediction();
            prediction.setPredictedYield(firstDouble(yieldData, 0.0, "predictedYield", "predicted_yield"));
            prediction.setYieldUnit(firstText(yieldData, "tons/hectare", "yieldUnit", "yield_unit", "unit"));
            prediction.setConfidence(firstDouble(yieldData, 0.75, "confidence"));
            Object factors = yieldData.get("factors");
            prediction.setFactors(factors == null ? "" : factors.toString());
            prediction.setRecommendations(joinText(yieldData.get("recommendations")));
            prediction.setPredictedAt(LocalDateTime.now());

            if (yieldData.containsKey("cropId")) {
                Optional<Crop> crop = cropRepository.findById(((Number) yieldData.get("cropId")).longValue());
                crop.ifPresent(prediction::setCrop);
            }

            YieldPrediction savedPrediction = yieldPredictionRepository.save(prediction);

            return ResponseEntity.ok(Map.of("message", "Yield prediction saved", "prediction", savedPrediction));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to record yield"));
        }
    }

    public ResponseEntity<?> getYieldHistory(Long cropId) {
        try {
            List<YieldPrediction> history = yieldPredictionRepository.findByCropIdOrderByPredictedAtDesc(cropId);

            Map<String, Object> response = new HashMap<>();
            response.put("cropId", cropId);
            response.put("history", history);
            response.put("totalRecords", history.size());

            if (!history.isEmpty()) {
                double avgYield = history.stream()
                        .mapToDouble(YieldPrediction::getPredictedYield)
                        .average()
                        .orElse(0.0);
                response.put("averageYield", avgYield);
            }

            return ResponseEntity.ok(response);

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to get yield history"));
        }
    }

    private Map<String, Object> buildYieldPayload(Map<String, Object> data) {
        Map<String, Object> payload = new HashMap<>();
        payload.put("crop_type", firstText(data, "rice", "crop_type", "crop", "cropName", "name"));
        payload.put("temperature", firstDouble(data, 25.0, "temperature"));
        payload.put("humidity", firstDouble(data, 60.0, "humidity"));
        payload.put("rainfall", firstDouble(data, 5.0, "rainfall", "precipitation"));
        payload.put("soil_N", firstDouble(data, 40.0, "soil_N", "nitrogen", "N"));
        payload.put("soil_P", firstDouble(data, 30.0, "soil_P", "phosphorus", "P"));
        payload.put("soil_K", firstDouble(data, 40.0, "soil_K", "potassium", "K"));
        payload.put("soil_pH", firstDouble(data, 6.8, "soil_pH", "ph", "pH", "phLevel"));
        return payload;
    }

    private Optional<Crop> resolveCrop(Map<String, Object> data) {
        if (!data.containsKey("cropId")) {
            return Optional.empty();
        }
        Object cropId = data.get("cropId");
        if (!(cropId instanceof Number)) {
            return Optional.empty();
        }
        return cropRepository.findById(((Number) cropId).longValue());
    }

    private void enrichPayloadFromCrop(Map<String, Object> payload, Crop crop) {
        if (crop.getName() != null && !crop.getName().trim().isEmpty()) {
            payload.put("crop_type", crop.getName().toLowerCase());
        }

        try {
            if (crop.getFarmer() != null) {
                double lat = crop.getFarmer().getLatitude();
                double lon = crop.getFarmer().getLongitude();
                Map<String, Object> weather = restTemplate.getForObject(
                        ML_SERVICE_URL + "/weather/predict?latitude=" + lat + "&longitude=" + lon,
                        Map.class);
                if (weather != null) {
                    payload.put("temperature", firstDouble(weather, firstDouble(payload, 25.0, "temperature"), "temperature"));
                    payload.put("humidity", firstDouble(weather, firstDouble(payload, 60.0, "humidity"), "humidity"));
                    payload.put("rainfall", firstDouble(weather, firstDouble(payload, 5.0, "rainfall"), "precipitation", "rainfall"));
                }
            }
        } catch (Exception ignored) {
        }
    }

    private String firstText(Map<String, Object> map, String fallback, String... keys) {
        if (map == null) {
            return fallback;
        }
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
        if (map == null) {
            return fallback;
        }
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

    @SuppressWarnings("unchecked")
    private String joinText(Object value) {
        if (value == null) {
            return "";
        }
        if (value instanceof String) {
            return ((String) value).trim();
        }
        if (value instanceof List) {
            StringBuilder sb = new StringBuilder();
            for (Object item : (List<Object>) value) {
                if (item == null) {
                    continue;
                }
                String text = item.toString().trim();
                if (text.isEmpty()) {
                    continue;
                }
                if (sb.length() > 0) {
                    sb.append("\n");
                }
                sb.append("- ").append(text);
            }
            return sb.toString();
        }
        return value.toString();
    }
}
