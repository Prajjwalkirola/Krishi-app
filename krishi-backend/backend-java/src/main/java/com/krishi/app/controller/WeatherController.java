package com.krishi.app.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import com.krishi.app.service.weather.WeatherService;

import jakarta.validation.Valid;
import java.util.Map;

@RestController
@RequestMapping("/api/weather")
public class WeatherController {

    @Autowired
    private WeatherService weatherService;

    @PostMapping("/predict")
    public ResponseEntity<?> predictWeather(@Valid @RequestBody Map<String, Object> request) {
        return weatherService.predictWeather(request);
    }

    @GetMapping("/logs")
    public ResponseEntity<?> getWeatherLogs(
            @RequestParam(required = false) Double latitude,
            @RequestParam(required = false) Double longitude,
            @RequestParam(defaultValue = "10") int limit) {
        return weatherService.getWeatherLogs(latitude, longitude, limit);
    }

    @PostMapping("/log")
    public ResponseEntity<?> saveWeatherLog(@Valid @RequestBody Map<String, Object> weatherData) {
        return weatherService.saveWeatherLog(weatherData);
    }

    @GetMapping("/forecast/{location}")
    public ResponseEntity<?> getWeatherForecast(@PathVariable String location) {
        return weatherService.getWeatherForecast(location);
    }
}
