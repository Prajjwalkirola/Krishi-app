package com.krishi.app.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import com.krishi.app.service.yield.YieldService;

import jakarta.validation.Valid;
import java.util.Map;

@RestController
@RequestMapping("/api/yield")
public class YieldController {

    @Autowired
    private YieldService yieldService;

    @PostMapping("/predict")
    public ResponseEntity<?> predictYield(@Valid @RequestBody Map<String, Object> predictionData) {
        return yieldService.predictYield(predictionData);
    }

    @GetMapping("/predictions")
    public ResponseEntity<?> getYieldPredictions(
            @RequestParam(value = "cropId", required = false) Long cropId,
            @RequestParam(defaultValue = "10") int limit) {
        return yieldService.getYieldPredictions(cropId, limit);
    }

    @GetMapping("/prediction/{id}")
    public ResponseEntity<?> getYieldPrediction(@PathVariable Long id) {
        return yieldService.getYieldPrediction(id);
    }

    @PostMapping("/record")
    public ResponseEntity<?> recordYield(@Valid @RequestBody Map<String, Object> yieldData) {
        return yieldService.recordYield(yieldData);
    }

    @GetMapping("/history/{cropId}")
    public ResponseEntity<?> getYieldHistory(@PathVariable Long cropId) {
        return yieldService.getYieldHistory(cropId);
    }
}
