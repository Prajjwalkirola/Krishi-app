package com.krishi.app.service.farmer;

import java.time.LocalDateTime;
import java.util.List;

import org.springframework.stereotype.Service;

import com.krishi.app.dto.farmer.FarmerRequestDTO;
import com.krishi.app.dto.farmer.FarmerResponseDTO;
import com.krishi.app.exception.ResourceNotFoundException;
import com.krishi.app.model.Farmer;
import com.krishi.app.repository.FarmerRepository;

@Service
public class FarmerService {

    private final FarmerRepository farmerRepository;

    public FarmerService(FarmerRepository farmerRepository) {
        this.farmerRepository = farmerRepository;
    }

    // ================= CREATE FARMER =================
    // 🔴 THIS IS THE METHOD YOUR CONTROLLER CALLS
    public FarmerResponseDTO create(FarmerRequestDTO dto) {

        // ✅ DUPLICATE PHONE CHECK (FIXES findByPhone ERROR)
        farmerRepository.findByPhone(dto.getPhone())
                .ifPresent(f -> {
                    throw new RuntimeException("Phone already registered");
                });

        Farmer farmer = new Farmer();
        farmer.setName(dto.getName());
        farmer.setPhone(dto.getPhone());
        farmer.setVillage(dto.getVillage());
        farmer.setDistrict(dto.getDistrict());
        farmer.setState(dto.getState());
        farmer.setLatitude(dto.getLatitude());
        farmer.setLongitude(dto.getLongitude());
        farmer.setLanguage(dto.getLanguage() != null ? dto.getLanguage() : "hi");

        // ✅ THESE TWO LINES FIX setCreatedAt RED LINE
        farmer.setActive(true);
        farmer.setCreatedAt(LocalDateTime.now());

        Farmer saved = farmerRepository.save(farmer);

        return mapToResponse(saved);
    }

    // ================= GET BY ID =================
    public FarmerResponseDTO getById(Long id) {

        Farmer farmer = farmerRepository.findByIdAndActiveTrue(id)
                .orElseThrow(() -> new ResourceNotFoundException("Farmer not found"));

        return mapToResponse(farmer);
    }

    // ================= GET ALL =================
    public List<FarmerResponseDTO> getAll() {

        return farmerRepository.findByActiveTrue()
                .stream()
                .map(this::mapToResponse)
                .toList();
    }

    // ================= MAPPER =================
    private FarmerResponseDTO mapToResponse(Farmer farmer) {

        FarmerResponseDTO dto = new FarmerResponseDTO();
        dto.setId(farmer.getId());
        dto.setName(farmer.getName());
        dto.setPhone(farmer.getPhone());
        dto.setVillage(farmer.getVillage());
        dto.setDistrict(farmer.getDistrict());
        dto.setState(farmer.getState());
        dto.setCreatedAt(farmer.getCreatedAt());

        return dto;
    }
}