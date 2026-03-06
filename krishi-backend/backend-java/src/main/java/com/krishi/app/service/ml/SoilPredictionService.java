package com.krishi.app.service.ml;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.krishi.app.dto.prediction.SoilPredictionDTO;
import com.krishi.app.model.Crop;
import com.krishi.app.model.PredictionLog;
import com.krishi.app.repository.CropRepository;
import com.krishi.app.repository.PredictionLogRepository;

@Service
@Transactional
public class SoilPredictionService {

    private final MLClientService mlClientService;
    private final PredictionLogRepository predictionLogRepository;
    private final CropRepository cropRepository;

    public SoilPredictionService(MLClientService mlClientService, PredictionLogRepository predictionLogRepository,
            CropRepository cropRepository) {
        this.mlClientService = mlClientService;
        this.predictionLogRepository = predictionLogRepository;
        this.cropRepository = cropRepository;
    }

    public SoilPredictionDTO predict(Long cropId) {
        Crop crop = cropRepository.findById(cropId)
                .orElseThrow(() -> new RuntimeException("Crop not found"));

        // Call ML service
        SoilPredictionDTO response = mlClientService.getSoilPrediction(crop);

        // Log prediction
        PredictionLog log = new PredictionLog();
        log.setPredictionType("SOIL");
        log.setRequestPayload("{\"cropId\":" + cropId + ", \"cropName\":\"" + crop.getName() + "\"}");
        log.setResponsePayload(response.toString());
        predictionLogRepository.save(log);

        return response;
    }
}
