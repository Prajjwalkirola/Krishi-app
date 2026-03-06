package com.krishi.app.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import com.krishi.app.service.soil.SoilService;

import jakarta.validation.Valid;
import java.util.Map;

@RestController
@RequestMapping("/api/soil")
public class SoilController {

    @Autowired
    private SoilService soilService;

    @PostMapping("/analyze")
    public ResponseEntity<?> analyzeSoil(@Valid @RequestBody Map<String, Object> soilData) {
        return soilService.analyzeSoil(soilData);
    }

    @GetMapping("/reports")
    public ResponseEntity<?> getSoilReports(
            @RequestParam(value = "cropId", required = false) Long cropId,
            @RequestParam(defaultValue = "10") int limit) {
        return soilService.getSoilReports(cropId, limit);
    }

    @GetMapping("/report/{id}")
    public ResponseEntity<?> getSoilReport(@PathVariable Long id) {
        return soilService.getSoilReport(id);
    }

    @PostMapping("/test")
    public ResponseEntity<?> saveSoilTest(@Valid @RequestBody Map<String, Object> testData) {
        return soilService.saveSoilTest(testData);
    }

    @GetMapping("/recommendations/{cropId}")
    public ResponseEntity<?> getSoilRecommendations(@PathVariable Long cropId) {
        return soilService.getSoilRecommendations(cropId);
    }
}
