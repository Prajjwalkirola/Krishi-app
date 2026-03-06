package com.krishi.app.controller;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.krishi.app.dto.prediction.SoilPredictionDTO;
import com.krishi.app.dto.prediction.WeatherPredictionDTO;
import com.krishi.app.dto.prediction.YieldPredictionDTO;
import com.krishi.app.service.ml.SoilPredictionService;
import com.krishi.app.service.ml.WeatherPredictionService;
import com.krishi.app.service.ml.YieldPredictionService;

@RestController
@RequestMapping("/api/predictions")
public class PredictionController {

    private final WeatherPredictionService weatherService;
    private final SoilPredictionService soilService;
    private final YieldPredictionService yieldService;

    public PredictionController(
            WeatherPredictionService weatherService,
            SoilPredictionService soilService,
            YieldPredictionService yieldService) {

        this.weatherService = weatherService;
        this.soilService = soilService;
        this.yieldService = yieldService;
    }

    // 🌦 WEATHER PREDICTION
    @GetMapping("/weather")
    public ResponseEntity<WeatherPredictionDTO> getWeatherPrediction(
            @RequestParam String location) {

        return ResponseEntity.ok(
                weatherService.predict(location));
    }

    // 🌱 SOIL PREDICTION
    @GetMapping("/soil")
    public ResponseEntity<SoilPredictionDTO> getSoilPrediction(
            @RequestParam Long cropId) {

        return ResponseEntity.ok(
                soilService.predict(cropId));
    }

    // 🌾 YIELD PREDICTION
    @GetMapping("/yield")
    public ResponseEntity<YieldPredictionDTO> getYieldPrediction(
            @RequestParam Long cropId) {

        return ResponseEntity.ok(
                yieldService.predict(cropId));
    }
}