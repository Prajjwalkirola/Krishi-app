package com.krishi.app.service.ml;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.krishi.app.dto.prediction.YieldPredictionDTO;
import com.krishi.app.model.Crop;
import com.krishi.app.model.PredictionLog;
import com.krishi.app.repository.CropRepository;
import com.krishi.app.repository.PredictionLogRepository;

@Service
@Transactional
public class YieldPredictionService {

    private final MLClientService mlClientService;
    private final PredictionLogRepository predictionLogRepository;
    private final CropRepository cropRepository;

    public YieldPredictionService(MLClientService mlClientService, PredictionLogRepository predictionLogRepository,
            CropRepository cropRepository) {
        this.mlClientService = mlClientService;
        this.predictionLogRepository = predictionLogRepository;
        this.cropRepository = cropRepository;
    }

    public YieldPredictionDTO predict(Long cropId) {
        Crop crop = cropRepository.findById(cropId)
                .orElseThrow(() -> new RuntimeException("Crop not found"));

        // Call ML service
        YieldPredictionDTO response = mlClientService.getYieldPrediction(crop);

        // Log prediction
        PredictionLog log = new PredictionLog();
        log.setPredictionType("YIELD");
        log.setRequestPayload("{\"cropId\":" + cropId + ", \"cropName\":\"" + crop.getName() + "\", \"area\":"
                + crop.getArea() + "}");
        log.setResponsePayload(response.toString());
        predictionLogRepository.save(log);

        return response;
    }
}
