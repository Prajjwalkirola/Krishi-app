package com.krishi.app.service.weather;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import com.krishi.app.model.WeatherLog;
import com.krishi.app.repository.WeatherLogRepository;

@Service
public class WeatherService {

    @Autowired
    private WeatherLogRepository weatherLogRepository;

    @Autowired
    private RestTemplate restTemplate;

    @Value("${weather.api.key}")
    private String weatherApiKey;

    @Value("${weather.api.base-url}")
    private String weatherApiBaseUrl;

    private static final String ML_SERVICE_URL = "http://ml-service:8000";

    public ResponseEntity<?> predictWeather(Map<String, Object> request) {
        try {
            String location = (String) request.get("location");
            if (location == null || location.trim().isEmpty()) {
                return ResponseEntity.badRequest().body(Map.of("error", "Location is required"));
            }

            // Call OpenWeatherMap API for current weather
            String currentWeatherUrl = weatherApiBaseUrl + "/weather?q=" + location + "&appid=" + weatherApiKey
                    + "&units=metric";
            Map<String, Object> currentWeather = restTemplate.getForObject(currentWeatherUrl, Map.class);

            // Extract relevant data
            Map<String, Object> main = (Map<String, Object>) currentWeather.get("main");
            Map<String, Object> wind = (Map<String, Object>) currentWeather.get("wind");
            List<Map<String, Object>> weatherList = (List<Map<String, Object>>) currentWeather.get("weather");
            String description = weatherList != null && !weatherList.isEmpty()
                    ? (String) weatherList.get(0).get("description")
                    : "Unknown";

            Map<String, Object> response = new HashMap<>();
            response.put("temperature", main.get("temp"));
            response.put("humidity", main.get("humidity"));
            response.put("pressure", main.get("pressure"));
            response.put("windSpeed", wind.get("speed"));
            response.put("description", description);
            response.put("location", currentWeather.get("name"));
            response.put("source", "OpenWeatherMap API");

            return ResponseEntity.ok(response);

        } catch (Exception e) {
            return ResponseEntity.internalServerError()
                    .body(Map.of("error", "Weather prediction failed: " + e.getMessage()));
        }
    }

    public ResponseEntity<?> getWeatherLogs(Double latitude, Double longitude, int limit) {
        try {
            List<WeatherLog> logs;

            if (latitude != null && longitude != null) {
                // Get logs near location (simplified - would need spatial queries)
                logs = weatherLogRepository.findTop10ByOrderByCreatedAtDesc();
            } else {
                logs = weatherLogRepository.findTop10ByOrderByCreatedAtDesc();
            }

            return ResponseEntity.ok(Map.of("logs", logs));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to retrieve weather logs"));
        }
    }

    public ResponseEntity<?> saveWeatherLog(Map<String, Object> weatherData) {
        try {
            WeatherLog log = new WeatherLog();
            log.setLatitude(((Number) weatherData.get("latitude")).doubleValue());
            log.setLongitude(((Number) weatherData.get("longitude")).doubleValue());
            log.setLocation((String) weatherData.get("location"));
            log.setTemperature(((Number) weatherData.get("temperature")).doubleValue());
            log.setHumidity(((Number) weatherData.get("humidity")).doubleValue());
            log.setRainfall(((Number) weatherData.get("rainfall")).doubleValue());
            log.setWindSpeed(((Number) weatherData.get("windSpeed")).doubleValue());
            log.setForecast((String) weatherData.get("forecast"));
            log.setRecordedAt(LocalDateTime.now());

            WeatherLog savedLog = weatherLogRepository.save(log);

            return ResponseEntity.ok(Map.of("message", "Weather log saved", "log", savedLog));

        } catch (Exception e) {
            return ResponseEntity.internalServerError().body(Map.of("error", "Failed to save weather log"));
        }
    }

    public ResponseEntity<?> getWeatherForecast(String location) {
        try {
            if (location == null || location.trim().isEmpty()) {
                return ResponseEntity.badRequest().body(Map.of("error", "Location is required"));
            }

            // Call OpenWeatherMap API for 5-day forecast
            String forecastUrl = weatherApiBaseUrl + "/forecast?q=" + location + "&appid=" + weatherApiKey
                    + "&units=metric";
            Map<String, Object> forecastResponse = restTemplate.getForObject(forecastUrl, Map.class);

            List<Map<String, Object>> list = (List<Map<String, Object>>) forecastResponse.get("list");
            String cityName = ((Map<String, Object>) forecastResponse.get("city")).get("name").toString();

            // Group by day and get daily forecasts
            Map<String, Map<String, Object>> dailyForecasts = new HashMap<>();
            for (Map<String, Object> item : list) {
                String dtTxt = (String) item.get("dt_txt");
                String day = dtTxt.split(" ")[0]; // Get date part

                if (!dailyForecasts.containsKey(day)) {
                    Map<String, Object> main = (Map<String, Object>) item.get("main");
                    List<Map<String, Object>> weather = (List<Map<String, Object>>) item.get("weather");
                    String condition = weather.get(0).get("description").toString();

                    Map<String, Object> dayData = new HashMap<>();
                    dayData.put("date", day);
                    dayData.put("temp", main.get("temp"));
                    dayData.put("temp_min", main.get("temp_min"));
                    dayData.put("temp_max", main.get("temp_max"));
                    dayData.put("humidity", main.get("humidity"));
                    dayData.put("condition", condition);
                    dayData.put("icon", weather.get(0).get("icon"));

                    dailyForecasts.put(day, dayData);
                }
            }

            Map<String, Object> response = new HashMap<>();
            response.put("location", cityName);
            response.put("forecast", "5-day weather forecast");
            response.put("days", dailyForecasts.values().stream().limit(5).toList());
            response.put("source", "OpenWeatherMap API");

            return ResponseEntity.ok(response);

        } catch (Exception e) {
            return ResponseEntity.internalServerError()
                    .body(Map.of("error", "Failed to get weather forecast: " + e.getMessage()));
        }
    }
}
