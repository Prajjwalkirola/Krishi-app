package com.krishi.app.dto.crop;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

public class CropRequestDTO {
    @NotBlank(message = "Crop name is required")
    private String name;

    @NotNull(message = "Area is required")
    @Positive(message = "Area must be greater than zero")
    private Double area;

    @NotNull(message = "Farmer ID is required")
    private Long farmerId;
    // Add other fields as needed

    public CropRequestDTO() {
    }

    public CropRequestDTO(String name, Double area, Long farmerId) {
        this.name = name;
        this.area = area;
        this.farmerId = farmerId;
    }

    // Getters and setters
    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public Double getArea() {
        return area;
    }

    public void setArea(Double area) {
        this.area = area;
    }

    public Long getFarmerId() {
        return farmerId;
    }

    public void setFarmerId(Long farmerId) {
        this.farmerId = farmerId;
    }
}
