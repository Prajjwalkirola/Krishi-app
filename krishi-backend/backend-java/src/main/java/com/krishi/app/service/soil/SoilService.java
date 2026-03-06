package com.krishi.app.service.soil;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import com.krishi.app.model.Crop;
import com.krishi.app.model.SoilReport;
import com.krishi.app.repository.CropRepository;
import com.krishi.app.repository.SoilReportRepository;

@Service
public class SoilService {

    @Autowired
    private SoilReportRepository soilReportRepository;

    @Autowired
    private CropRepository cropRepository;

    @Autowired
    private RestTemplate restTemplate;

    private static final String ML_SERVICE_URL = "http://ml-service:8000";

    public ResponseEntity<?> analyzeSoil(Map<String, Object> soilData) {
        try {
            Map<String, Object> payload = new HashMap<>();
            payload.put("N", firstDouble(soilData, 40.0, "N", "nitrogen"));
            payload.put("P", firstDouble(soilData, 30.0, "P", "phosphorus"));
            payload.put("K", firstDouble(soilData, 40.0, "K", "potassium"));
            payload.put("pH", firstDouble(soilData, 6.8, "pH", "ph", "phLevel", "ph_level"));
            payload.put("temperature", firstDouble(soilData, 25.0, "temperature"));
            payload.put("humidity", firstDouble(soilData, 60.0, "humidity", "moisture"));
            payload.put("rainfall", firstDouble(soilData, 5.0, "rainfall", "precipitation"));

            if (soilData.containsKey("location_data")) {
                payload.put("location_data", soilData.get("location_data"));
            } else if (soilData.containsKey("latitude") && soilData.containsKey("longitude")) {
                Map<String, Object> location = new HashMap<>();
                location.put("latitude", firstDouble(soilData, 0.0, "latitude"));
                location.put("longitude", firstDouble(soilData, 0.0, "longitude"));
                payload.put("location_data", location);
            }

            Map<String, Object> mlResponse = restTemplate.postForObject(
                    ML_SERVICE_URL + "/soil/analyze",
                    payload,
                    Map.class);
            if (mlResponse == null) {
                return ResponseEntity.internalServerError().body(Map.of("error", "ML service returned empty response"));
            }

            Map<String, Object> response = new HashMap<>();
            response.put("soil_health_score", firstDouble(mlResponse, 70.0, "soil_health_score"));
            response.put("fertility_class", firstText(mlResponse, "Medium", "fertility_class", "soil_type"));
            response.put("soil_type", firstText(mlResponse, "Unknown", "soil_type", "fertility_class"));
            response.put("ph_level", firstDouble(mlResponse, firstDouble(payload, 6.8, "pH"), "ph_level", "ph"));
            response.put("nitrogen", firstDouble(mlResponse, firstDouble(payload, 40.0, "N"), "nitrogen", "N"));
            response.put("phosphorus", firstDouble(mlResponse, firstDouble(payload, 30.0, "P"), "phosphorus", "P"));
            response.put("potassium", firstDouble(mlResponse, firstDouble(payload, 40.0, "K"), "potassium", "K"));
            response.put("organic_matter", firstDouble(mlResponse, 0.0, "organic_matter", "organicMatter"));
            response.put("moisture", firstDouble(mlResponse, firstDouble(payload, 60.0, "humidity"), "moisture"));
            response.put("confidence", firstDouble(mlResponse, 0.75, "confidence"));
            response.put("recommendations", joinText(mlResponse.get("recommendations")));
            response.put("recommendations_list", toStringList(mlResponse.get("recommendations")));
            response.put("raw_ml_response", mlResponse);

            return ResponseEntity.ok(response);

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Soil analysis failed: " + e.getMessage()));
        }
    }

    public ResponseEntity<?> getSoilReports(Long cropId, int limit) {
        try {
            List<SoilReport> reports;

            if (cropId != null) {
                reports = soilReportRepository.findByCropIdOrderByTestedAtDesc(cropId);
            } else {
                reports = soilReportRepository.findTop10ByOrderByTestedAtDesc();
            }

            return ResponseEntity.ok(Map.of("reports", reports));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to retrieve soil reports"));
        }
    }

    public ResponseEntity<?> getSoilReport(Long id) {
        try {
            Optional<SoilReport> report = soilReportRepository.findById(id);

            if (report.isEmpty()) {
                return ResponseEntity.notFound().build();
            }

            return ResponseEntity.ok(report.get());

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to retrieve soil report"));
        }
    }

    public ResponseEntity<?> saveSoilTest(Map<String, Object> testData) {
        try {
            SoilReport report = new SoilReport();
            report.setPhLevel(((Number) testData.get("phLevel")).doubleValue());
            report.setNitrogen(((Number) testData.get("nitrogen")).doubleValue());
            report.setPhosphorus(((Number) testData.get("phosphorus")).doubleValue());
            report.setPotassium(((Number) testData.get("potassium")).doubleValue());
            report.setOrganicMatter(((Number) testData.get("organicMatter")).doubleValue());
            report.setSoilType((String) testData.get("soilType"));
            report.setRecommendations((String) testData.get("recommendations"));
            report.setTestedAt(LocalDateTime.now());

            if (testData.containsKey("cropId")) {
                Optional<Crop> crop = cropRepository.findById(((Number) testData.get("cropId")).longValue());
                crop.ifPresent(report::setCrop);
            }

            if (testData.containsKey("latitude") && testData.containsKey("longitude")) {
                report.setLatitude(((Number) testData.get("latitude")).doubleValue());
                report.setLongitude(((Number) testData.get("longitude")).doubleValue());
            }

            SoilReport savedReport = soilReportRepository.save(report);

            return ResponseEntity.ok(Map.of("message", "Soil test saved", "report", savedReport));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to save soil test"));
        }
    }

    public ResponseEntity<?> getSoilRecommendations(Long cropId) {
        try {
            Optional<Crop> cropOpt = cropRepository.findById(cropId);
            if (cropOpt.isEmpty()) {
                return ResponseEntity.badRequest().body(Map.of("error", "Crop not found"));
            }

            Crop crop = cropOpt.get();
            Map<String, Object> analyzePayload = new HashMap<>();
            analyzePayload.put("N", 40.0);
            analyzePayload.put("P", 30.0);
            analyzePayload.put("K", 40.0);
            analyzePayload.put("pH", 6.8);
            analyzePayload.put("temperature", 25.0);
            analyzePayload.put("humidity", 60.0);
            analyzePayload.put("rainfall", 5.0);

            try {
                if (crop.getFarmer() != null) {
                    Map<String, Object> location = new HashMap<>();
                    location.put("latitude", crop.getFarmer().getLatitude());
                    location.put("longitude", crop.getFarmer().getLongitude());
                    analyzePayload.put("location_data", location);
                }
            } catch (Exception ignored) {
            }

            Map<String, Object> mlResponse = restTemplate.postForObject(
                    ML_SERVICE_URL + "/soil/analyze",
                    analyzePayload,
                    Map.class);
            if (mlResponse == null) {
                return ResponseEntity.internalServerError().body(Map.of("error", "ML service returned empty response"));
            }

            List<String> recommendationLines = toStringList(mlResponse.get("recommendations"));
            List<Map<String, String>> recommendationObjects = new ArrayList<>();
            for (String line : recommendationLines) {
                Map<String, String> row = new HashMap<>();
                row.put("type", "Practice");
                row.put("name", line);
                recommendationObjects.add(row);
            }

            Map<String, Object> recommendations = new HashMap<>();
            recommendations.put("cropId", cropId);
            recommendations.put("cropName", crop.getName());
            recommendations.put("soil_type", firstText(mlResponse, "Unknown", "soil_type", "fertility_class"));
            recommendations.put("recommendations", recommendationObjects);
            recommendations.put("recommendations_text", joinText(mlResponse.get("recommendations")));
            recommendations.put("analysis", "Soil recommendations generated by ML pipeline");
            recommendations.put("confidence", firstDouble(mlResponse, 0.75, "confidence"));
            recommendations.put("raw_ml_response", mlResponse);

            return ResponseEntity.ok(recommendations);

        } catch (Exception e) {
            return ResponseEntity.internalServerError()
                    .body(Map.of("error", "Failed to get soil recommendations: " + e.getMessage()));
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
        List<String> items = toStringList(value);
        if (items.isEmpty()) {
            return "";
        }
        StringBuilder sb = new StringBuilder();
        for (String item : items) {
            if (sb.length() > 0) {
                sb.append("\n");
            }
            sb.append("- ").append(item);
        }
        return sb.toString();
    }
}
