package com.krishi.app.controller;

import com.krishi.app.dto.farmer.FarmerRequestDTO;
import com.krishi.app.dto.farmer.FarmerResponseDTO;
import com.krishi.app.service.farmer.FarmerService;

import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/farmers")
public class FarmerController {

    private final FarmerService farmerService;

    public FarmerController(FarmerService farmerService) {
        this.farmerService = farmerService;
    }

    @PostMapping
    public ResponseEntity<FarmerResponseDTO> create(@Valid @RequestBody FarmerRequestDTO dto) {
        return ResponseEntity.ok(farmerService.create(dto));
    }

    @GetMapping
    public ResponseEntity<List<FarmerResponseDTO>> getAll() {
        return ResponseEntity.ok(farmerService.getAll());
    }
}