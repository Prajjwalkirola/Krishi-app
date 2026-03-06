package com.krishi.app.service.crop;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.stream.Collectors;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import com.krishi.app.dto.crop.CropRequestDTO;
import com.krishi.app.dto.crop.CropResponseDTO;
import com.krishi.app.model.Crop;
import com.krishi.app.model.Farmer;
import com.krishi.app.repository.CropRepository;
import com.krishi.app.repository.FarmerRepository;

@Service
public class CropService {

    @Autowired
    private CropRepository cropRepository;

    @Autowired
    private FarmerRepository farmerRepository;

    // Existing methods
    public Crop createCrop(Crop crop) {
        applyDefaults(crop);
        crop.setCreatedAt(LocalDateTime.now());
        return cropRepository.save(crop);
    }

    public List<Crop> getCropsByFarmer(Farmer farmer) {
        return cropRepository.findByFarmer(farmer);
    }

    public Optional<Crop> getCropById(Long id) {
        return cropRepository.findById(id);
    }

    public Crop updateCrop(Crop crop) {
        return cropRepository.save(crop);
    }

    public void deleteCrop(Long id) {
        cropRepository.deleteById(id);
    }

    public List<Crop> getCropsByHealthStatus(Farmer farmer, String healthStatus) {
        return cropRepository.findByFarmerAndHealthStatus(farmer, healthStatus);
    }

    public List<Crop> getCropsByType(Farmer farmer, String type) {
        return cropRepository.findByFarmerAndType(farmer, type);
    }

    // New methods to match CropController
    public CropResponseDTO create(CropRequestDTO dto) {
        Farmer farmer = farmerRepository.findById(dto.getFarmerId())
                .orElseThrow(() -> new RuntimeException("Farmer not found"));
        Crop crop = new Crop();
        crop.setName(dto.getName());
        crop.setCropName(dto.getName());
        crop.setSeason("General");
        crop.setSowingDate(LocalDate.now());
        crop.setType(dto.getName());
        crop.setArea(dto.getArea());
        crop.setAreaInAcre(dto.getArea());
        crop.setFarmer(farmer);
        crop.setCreatedAt(LocalDateTime.now());
        applyDefaults(crop);
        Crop saved = cropRepository.save(crop);
        return new CropResponseDTO(saved.getId(), saved.getName(), saved.getArea(), saved.getFarmer().getId(),
                saved.getCreatedAt());
    }

    public List<CropResponseDTO> getByFarmer(Long farmerId) {
        Farmer farmer = farmerRepository.findById(farmerId)
                .orElseThrow(() -> new RuntimeException("Farmer not found"));
        return cropRepository.findByFarmer(farmer).stream()
                .map(c -> new CropResponseDTO(c.getId(), c.getName(), c.getArea(), c.getFarmer().getId(),
                        c.getCreatedAt()))
                .collect(Collectors.toList());
    }

    public CropResponseDTO createCrop(Map<String, Object> cropData) {
        String name = getString(cropData, "name", "cropName");
        Double area = getDouble(cropData, "area", "areaInAcre");
        Long farmerId = getLong(cropData, "farmerId");
        String season = getString(cropData, "season");
        LocalDate sowingDate = getLocalDate(cropData, "sowingDate");

        if (name == null || name.isBlank()) {
            throw new RuntimeException("Crop name is required");
        }
        if (area == null) {
            throw new RuntimeException("Crop area is required");
        }
        if (farmerId == null) {
            throw new RuntimeException("Farmer ID is required");
        }

        Farmer farmer = farmerRepository.findById(farmerId)
                .orElseThrow(() -> new RuntimeException("Farmer not found"));
        Crop crop = new Crop();
        crop.setName(name);
        crop.setCropName(name);
        crop.setSeason((season == null || season.isBlank()) ? "General" : season);
        crop.setSowingDate(sowingDate != null ? sowingDate : LocalDate.now());
        crop.setType(name);
        crop.setArea(area);
        crop.setAreaInAcre(area);
        crop.setFarmer(farmer);
        crop.setCreatedAt(LocalDateTime.now());
        applyDefaults(crop);
        Crop saved = cropRepository.save(crop);
        return new CropResponseDTO(saved.getId(), saved.getName(), saved.getArea(), saved.getFarmer().getId(),
                saved.getCreatedAt());
    }

    public List<CropResponseDTO> getAllCrops(Long farmerId) {
        if (farmerId != null) {
            Farmer farmer = farmerRepository.findById(farmerId)
                    .orElseThrow(() -> new RuntimeException("Farmer not found"));
            return cropRepository.findByFarmer(farmer).stream()
                    .map(c -> new CropResponseDTO(c.getId(), c.getName(), c.getArea(), c.getFarmer().getId(),
                            c.getCreatedAt()))
                    .collect(Collectors.toList());
        } else {
            return cropRepository.findAll().stream()
                    .map(c -> new CropResponseDTO(c.getId(), c.getName(), c.getArea(), c.getFarmer().getId(),
                            c.getCreatedAt()))
                    .collect(Collectors.toList());
        }
    }

    public CropResponseDTO getCropByIdDTO(Long id) {
        Crop crop = cropRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Crop not found"));
        return new CropResponseDTO(crop.getId(), crop.getName(), crop.getArea(), crop.getFarmer().getId(),
                crop.getCreatedAt());
    }

    public CropResponseDTO updateCrop(Long id, Map<String, Object> cropData) {
        Crop crop = cropRepository.findById(id)
                .orElseThrow(() -> new RuntimeException("Crop not found"));
        String name = getString(cropData, "name", "cropName");
        if (name != null && !name.isBlank()) {
            crop.setName(name);
            crop.setCropName(name);
        }
        Double area = getDouble(cropData, "area", "areaInAcre");
        if (area != null) {
            crop.setArea(area);
            crop.setAreaInAcre(area);
        }
        String season = getString(cropData, "season");
        if (season != null && !season.isBlank()) {
            crop.setSeason(season);
        }
        LocalDate sowingDate = getLocalDate(cropData, "sowingDate");
        if (sowingDate != null) {
            crop.setSowingDate(sowingDate);
        }
        applyDefaults(crop);
        Crop saved = cropRepository.save(crop);
        return new CropResponseDTO(saved.getId(), saved.getName(), saved.getArea(), saved.getFarmer().getId(),
                saved.getCreatedAt());
    }

    public List<?> getCropTasks(Long cropId) {
        // Assuming tasks are from TaskService or similar, but for now return empty list
        // Need to integrate with TaskService
        return List.of(); // Placeholder
    }

    private void applyDefaults(Crop crop) {
        if ((crop.getName() == null || crop.getName().isBlank())
                && crop.getCropName() != null && !crop.getCropName().isBlank()) {
            crop.setName(crop.getCropName());
        }
        if (crop.getCropName() == null || crop.getCropName().isBlank()) {
            crop.setCropName(crop.getName());
        }
        if (crop.getType() == null || crop.getType().isBlank()) {
            crop.setType(crop.getName());
        }
        if (crop.getSeason() == null || crop.getSeason().isBlank()) {
            crop.setSeason("General");
        }
        if (crop.getSowingDate() == null) {
            crop.setSowingDate(LocalDate.now());
        }
        if (crop.getArea() == null && crop.getAreaInAcre() != null) {
            crop.setArea(crop.getAreaInAcre());
        }
        if (crop.getAreaInAcre() == null) {
            crop.setAreaInAcre(crop.getArea() != null ? crop.getArea() : 0.0);
        }
        if (crop.getHealthStatus() == null || crop.getHealthStatus().isBlank()) {
            crop.setHealthStatus("Good");
        }
        if (crop.getPlantingDate() == null) {
            crop.setPlantingDate(LocalDateTime.now());
        }
        if (crop.getExpectedHarvestDate() == null) {
            crop.setExpectedHarvestDate(LocalDateTime.now().plusMonths(4));
        }
        if (crop.getActive() == null) {
            crop.setActive(true);
        }
    }

    private String getString(Map<String, Object> data, String... keys) {
        for (String key : keys) {
            Object value = data.get(key);
            if (value != null) {
                String text = value.toString().trim();
                if (!text.isEmpty()) {
                    return text;
                }
            }
        }
        return null;
    }

    private Double getDouble(Map<String, Object> data, String... keys) {
        for (String key : keys) {
            Object value = data.get(key);
            if (value instanceof Number) {
                return ((Number) value).doubleValue();
            }
            if (value instanceof String) {
                String text = ((String) value).trim();
                if (text.isEmpty()) {
                    continue;
                }
                try {
                    return Double.parseDouble(text);
                } catch (NumberFormatException ignored) {
                }
            }
        }
        return null;
    }

    private Long getLong(Map<String, Object> data, String... keys) {
        for (String key : keys) {
            Object value = data.get(key);
            if (value instanceof Number) {
                return ((Number) value).longValue();
            }
            if (value instanceof String) {
                String text = ((String) value).trim();
                if (text.isEmpty()) {
                    continue;
                }
                try {
                    return Long.parseLong(text);
                } catch (NumberFormatException ignored) {
                }
            }
        }
        return null;
    }

    private LocalDate getLocalDate(Map<String, Object> data, String key) {
        Object value = data.get(key);
        if (value == null) {
            return null;
        }
        if (value instanceof String) {
            String text = ((String) value).trim();
            if (text.isEmpty()) {
                return null;
            }
            try {
                return LocalDate.parse(text.substring(0, 10));
            } catch (Exception ignored) {
            }
        }
        return null;
    }
}
