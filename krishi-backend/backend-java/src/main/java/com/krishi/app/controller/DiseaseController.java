package com.krishi.app.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import com.krishi.app.service.disease.DiseaseService;

import jakarta.validation.Valid;
import java.util.Map;

@RestController
@RequestMapping("/api/disease")
public class DiseaseController {

    @Autowired
    private DiseaseService diseaseService;

    @PostMapping("/predict")
    public ResponseEntity<?> predictDisease(
            @RequestParam("image") MultipartFile image,
            @RequestParam(value = "cropId", required = false) Long cropId) {
        return diseaseService.predictDisease(image, cropId);
    }

    @GetMapping("/predictions")
    public ResponseEntity<?> getDiseasePredictions(
            @RequestParam(value = "cropId", required = false) Long cropId,
            @RequestParam(defaultValue = "10") int limit) {
        return diseaseService.getDiseasePredictions(cropId, limit);
    }

    @GetMapping("/prediction/{id}")
    public ResponseEntity<?> getDiseasePrediction(@PathVariable Long id) {
        return diseaseService.getDiseasePrediction(id);
    }

    @PostMapping("/analyze")
    public ResponseEntity<?> analyzeDiseaseImage(@Valid @RequestBody Map<String, Object> request) {
        return diseaseService.analyzeDiseaseImage(request);
    }

    @PostMapping("/save")
    public ResponseEntity<?> saveDiseaseResult(@Valid @RequestBody Map<String, Object> request) {
        return diseaseService.saveDiseaseResult(request);
    }
}
