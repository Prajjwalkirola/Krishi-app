package com.krishi.app.service.crop;

import java.time.LocalDate;
import java.util.HashMap;
import java.util.Map;

import org.springframework.stereotype.Service;

@Service
public class CropLifeCycleService {

    public Map<String, Object> buildLifeCycleSummary(String cropName, LocalDate sowingDate) {
        Map<String, Object> response = new HashMap<>();
        response.put("cropName", cropName);
        response.put("sowingDate", sowingDate);
        response.put("vegetativeStart", sowingDate.plusDays(10));
        response.put("floweringStart", sowingDate.plusDays(45));
        response.put("harvestWindowStart", sowingDate.plusDays(95));
        response.put("harvestWindowEnd", sowingDate.plusDays(120));
        return response;
    }
}
