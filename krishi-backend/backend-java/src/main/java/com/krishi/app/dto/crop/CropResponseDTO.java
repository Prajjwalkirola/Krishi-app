package com.krishi.app.dto.crop;

import java.time.LocalDateTime;

public class CropResponseDTO {
    private Long id;
    private String cropName;
    private Double areaInAcre;
    private Long farmerId;
    private LocalDateTime createdAt;
    // Add other fields as needed

    public CropResponseDTO() {
    }

    public CropResponseDTO(Long id, String cropName, Double areaInAcre, Long farmerId, LocalDateTime createdAt) {
        this.id = id;
        this.cropName = cropName;
        this.areaInAcre = areaInAcre;
        this.farmerId = farmerId;
        this.createdAt = createdAt;
    }

    // Getters and setters
    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public String getCropName() {
        return cropName;
    }

    public void setCropName(String cropName) {
        this.cropName = cropName;
    }

    public Double getAreaInAcre() {
        return areaInAcre;
    }

    public void setAreaInAcre(Double areaInAcre) {
        this.areaInAcre = areaInAcre;
    }

    public Long getFarmerId() {
        return farmerId;
    }

    public void setFarmerId(Long farmerId) {
        this.farmerId = farmerId;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public void setCreatedAt(LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }
}
