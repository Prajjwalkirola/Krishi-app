package com.krishi.app.service.ml;

import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import com.krishi.app.dto.prediction.SoilPredictionDTO;
import com.krishi.app.dto.prediction.WeatherPredictionDTO;
import com.krishi.app.dto.prediction.YieldPredictionDTO;
import com.krishi.app.model.Crop;
import com.krishi.app.model.Farmer;

@Service
public class MLClientService {

    @Autowired
    private RestTemplate restTemplate;

    @Value("${ml.service.url:http://localhost:8000}")
    private String mlServiceUrl;

    public WeatherPredictionDTO getWeatherPrediction(String location) {
        try {
            String encoded = URLEncoder.encode(location, StandardCharsets.UTF_8);
            String url = mlServiceUrl + "/weather/predict?location=" + encoded;
            Map<String, Object> data = getForMap(url);

            WeatherPredictionDTO dto = new WeatherPredictionDTO();
            dto.setTemperature(
                    firstDouble(data, 0.0, "temperature", "temp"));
            dto.setHumidity(firstDouble(data, 0.0, "humidity"));
            dto.setPrecipitation(
                    firstDouble(data, 0.0, "precipitation", "rainfall"));
            dto.setWindSpeed(
                    firstDouble(data, 0.0, "wind_speed", "windSpeed"));
            dto.setCondition(firstText(data, "Unknown", "condition", "weather_condition"));
            dto.setForecast(toMapList(data.get("forecast")));
            dto.setConfidence(firstDouble(data, 0.85, "confidence"));
            return dto;
        } catch (Exception e) {
            throw new RuntimeException("Failed to get weather prediction", e);
        }
    }

    public SoilPredictionDTO getSoilPrediction(Crop crop) {
        try {
            Map<String, Object> payload = new HashMap<>();
            payload.put("N", 40.0);
            payload.put("P", 30.0);
            payload.put("K", 40.0);
            payload.put("pH", 6.8);
            payload.put("temperature", 25.0);
            payload.put("humidity", 60.0);
            payload.put("rainfall", 5.0);

            Double lat = getFarmerLatitude(crop);
            Double lon = getFarmerLongitude(crop);
            if (lat != null && lon != null) {
                Map<String, Object> locationData = new HashMap<>();
                locationData.put("latitude", lat);
                locationData.put("longitude", lon);
                payload.put("location_data", locationData);
            }

            Map<String, Object> soilAnalysis = postForMap(mlServiceUrl + "/soil/analyze", payload);
            Map<String, Object> soilLocation = new HashMap<>();
            if (lat != null && lon != null) {
                try {
                    String url = mlServiceUrl + "/soil/location?lat=" + lat + "&lon=" + lon;
                    soilLocation = getForMap(url);
                } catch (Exception ignored) {
                }
            }

            SoilPredictionDTO dto = new SoilPredictionDTO();
            dto.setSoilType(firstText(
                    soilAnalysis,
                    firstText(soilLocation, "Unknown", "soil_texture"),
                    "soil_type",
                    "fertility_class"));
            dto.setPhLevel(firstDouble(
                    soilAnalysis,
                    firstDouble(soilLocation, 6.5, "ph"),
                    "ph_level",
                    "ph",
                    "pH"));
            dto.setNitrogen(firstDouble(
                    soilAnalysis,
                    firstDouble(soilLocation, 0.0, "nitrogen"),
                    "nitrogen",
                    "N"));
            dto.setPhosphorus(firstDouble(
                    soilAnalysis,
                    0.0,
                    "phosphorus",
                    "P"));
            dto.setPotassium(firstDouble(
                    soilAnalysis,
                    0.0,
                    "potassium",
                    "K"));
            dto.setOrganicMatter(firstDouble(
                    soilAnalysis,
                    firstDouble(soilLocation, 0.0, "organic_carbon"),
                    "organic_matter",
                    "organicMatter"));
            dto.setMoisture(firstDouble(
                    soilAnalysis,
                    firstDouble(payload, 60.0, "humidity"),
                    "moisture"));
            dto.setSoilHealthScore(firstDouble(
                    soilAnalysis,
                    deriveHealthScore(dto.getSoilType()),
                    "soil_health_score"));
            dto.setRecommendations(joinText(soilAnalysis.get("recommendations")));
            dto.setConfidence(firstDouble(soilAnalysis, 0.75, "confidence"));
            return dto;
        } catch (Exception e) {
            throw new RuntimeException("Failed to get soil prediction", e);
        }
    }

    public YieldPredictionDTO getYieldPrediction(Crop crop) {
        try {
            Map<String, Object> payload = new HashMap<>();
            payload.put("crop_type", crop != null && crop.getName() != null ? crop.getName().toLowerCase() : "rice");
            payload.put("temperature", 25.0);
            payload.put("humidity", 60.0);
            payload.put("rainfall", 5.0);
            payload.put("soil_N", 40.0);
            payload.put("soil_P", 30.0);
            payload.put("soil_K", 40.0);
            payload.put("soil_pH", 6.8);

            try {
                SoilPredictionDTO soil = getSoilPrediction(crop);
                payload.put("soil_N", soil.getNitrogen());
                payload.put("soil_P", soil.getPhosphorus());
                payload.put("soil_K", soil.getPotassium());
                payload.put("soil_pH", soil.getPhLevel());
            } catch (Exception ignored) {
            }

            Double lat = getFarmerLatitude(crop);
            Double lon = getFarmerLongitude(crop);
            if (lat != null && lon != null) {
                try {
                    Map<String, Object> weather = getForMap(mlServiceUrl + "/weather/predict?latitude=" + lat + "&longitude=" + lon);
                    payload.put("temperature", firstDouble(weather, 25.0, "temperature"));
                    payload.put("humidity", firstDouble(weather, 60.0, "humidity"));
                    payload.put("rainfall", firstDouble(weather, 5.0, "precipitation", "rainfall"));
                } catch (Exception ignored) {
                }
            }

            Map<String, Object> response = postForMap(mlServiceUrl + "/yield/predict", payload);

            YieldPredictionDTO dto = new YieldPredictionDTO();
            dto.setCropId(crop != null ? crop.getId() : null);
            dto.setPredictedYield(firstDouble(response, 0.0, "predicted_yield", "predictedYield"));
            dto.setUnit(firstText(response, "tons/hectare", "yield_unit", "unit", "yieldUnit"));
            dto.setConfidence(firstDouble(response, 0.75, "confidence"));

            Object factors = response.get("factors");
            if (factors instanceof Map) {
                dto.setFactors((Map<String, Object>) factors);
            } else {
                Map<String, Object> computedFactors = new HashMap<>();
                computedFactors.put("temperature", payload.get("temperature"));
                computedFactors.put("humidity", payload.get("humidity"));
                computedFactors.put("rainfall", payload.get("rainfall"));
                computedFactors.put("soil_ph", payload.get("soil_pH"));
                dto.setFactors(computedFactors);
            }

            dto.setRecommendations(joinText(response.get("recommendations")));
            return dto;
        } catch (Exception e) {
            throw new RuntimeException("Failed to get yield prediction", e);
        }
    }

    @SuppressWarnings("unchecked")
    private Map<String, Object> getForMap(String url) {
        Map<String, Object> response = restTemplate.getForObject(url, Map.class);
        if (response == null) {
            return new HashMap<>();
        }
        return response;
    }

    @SuppressWarnings("unchecked")
    private Map<String, Object> postForMap(String url, Map<String, Object> payload) {
        Map<String, Object> response = restTemplate.postForObject(url, payload, Map.class);
        if (response == null) {
            return new HashMap<>();
        }
        return response;
    }

    private Double getFarmerLatitude(Crop crop) {
        if (crop == null) {
            return null;
        }
        Farmer farmer = crop.getFarmer();
        if (farmer == null) {
            return null;
        }
        try {
            return farmer.getLatitude();
        } catch (Exception e) {
            return null;
        }
    }

    private Double getFarmerLongitude(Crop crop) {
        if (crop == null) {
            return null;
        }
        Farmer farmer = crop.getFarmer();
        if (farmer == null) {
            return null;
        }
        try {
            return farmer.getLongitude();
        } catch (Exception e) {
            return null;
        }
    }

    @SuppressWarnings("unchecked")
    private List<Map<String, Object>> toMapList(Object value) {
        List<Map<String, Object>> out = new ArrayList<>();
        if (!(value instanceof List)) {
            return out;
        }
        for (Object item : (List<Object>) value) {
            if (item instanceof Map) {
                out.add((Map<String, Object>) item);
            }
        }
        return out;
    }

    private double firstDouble(Map<String, Object> map, double fallback, String... keys) {
        if (map == null) {
            return fallback;
        }
        for (String key : keys) {
            Object value = map.get(key);
            Double parsed = parseDouble(value);
            if (parsed != null) {
                return parsed;
            }
        }
        return fallback;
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

    private Double parseDouble(Object value) {
        if (value instanceof Number) {
            return ((Number) value).doubleValue();
        }
        if (value instanceof String) {
            String text = ((String) value).trim();
            if (text.isEmpty()) {
                return null;
            }
            try {
                return Double.parseDouble(text);
            } catch (NumberFormatException ignored) {
                return null;
            }
        }
        return null;
    }

    private double deriveHealthScore(String fertilityClass) {
        if (fertilityClass == null) {
            return 70.0;
        }
        String value = fertilityClass.toLowerCase();
        if (value.contains("high")) {
            return 88.0;
        }
        if (value.contains("low")) {
            return 45.0;
        }
        return 70.0;
    }
}
