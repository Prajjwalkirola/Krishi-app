package com.krishi.app.controller;

import com.krishi.app.dto.crop.CropRequestDTO;
import com.krishi.app.dto.crop.CropResponseDTO;
import com.krishi.app.service.crop.CropService;

import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/crops")

public class CropController {

    private final CropService cropService;

    public CropController(CropService cropService) {
        this.cropService = cropService;
    }

    @PostMapping
    public ResponseEntity<CropResponseDTO> create(@Valid @RequestBody CropRequestDTO dto) {
        return ResponseEntity.ok(cropService.create(dto));
    }

    @GetMapping("/farmer/{farmerId}")
    public ResponseEntity<List<CropResponseDTO>> getByFarmer(@PathVariable Long farmerId) {
        return ResponseEntity.ok(cropService.getByFarmer(farmerId));
    }

    @PostMapping("/create")
    public ResponseEntity<CropResponseDTO> createCrop(@Valid @RequestBody Map<String, Object> cropData) {
        return ResponseEntity.ok(cropService.createCrop(cropData));
    }

    @GetMapping
    public ResponseEntity<List<CropResponseDTO>> getAllCrops(
            @RequestParam(value = "farmerId", required = false) Long farmerId) {
        return ResponseEntity.ok(cropService.getAllCrops(farmerId));
    }

    @GetMapping("/{id}")
    public ResponseEntity<CropResponseDTO> getCropById(@PathVariable Long id) {
        return ResponseEntity.ok(cropService.getCropByIdDTO(id));
    }

    @PutMapping("/{id}")
    public ResponseEntity<CropResponseDTO> updateCrop(@PathVariable Long id,
            @Valid @RequestBody Map<String, Object> cropData) {
        return ResponseEntity.ok(cropService.updateCrop(id, cropData));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteCrop(@PathVariable Long id) {
        cropService.deleteCrop(id);
        return ResponseEntity.ok().build();
    }

    @GetMapping("/{cropId}/tasks")
    public ResponseEntity<List<?>> getCropTasks(@PathVariable Long cropId) {
        return ResponseEntity.ok(cropService.getCropTasks(cropId));
    }
}
