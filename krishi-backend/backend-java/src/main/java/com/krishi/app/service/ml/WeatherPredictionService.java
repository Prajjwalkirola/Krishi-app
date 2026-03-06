package com.krishi.app.service.ml;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.krishi.app.dto.prediction.WeatherPredictionDTO;
import com.krishi.app.model.PredictionLog;
import com.krishi.app.repository.PredictionLogRepository;

@Service
@Transactional
public class WeatherPredictionService {

    private final MLClientService mlClientService;
    private final PredictionLogRepository predictionLogRepository;

    public WeatherPredictionService(MLClientService mlClientService, PredictionLogRepository predictionLogRepository) {
        this.mlClientService = mlClientService;
        this.predictionLogRepository = predictionLogRepository;
    }

    public WeatherPredictionDTO predict(String location) {
        // Call ML service
        WeatherPredictionDTO response = mlClientService.getWeatherPrediction(location);

        // Log prediction
        PredictionLog log = new PredictionLog();
        log.setPredictionType("WEATHER");
        log.setRequestPayload("{\"location\":\"" + location + "\"}");
        log.setResponsePayload(response.toString());
        predictionLogRepository.save(log);

        return response;
    }
}
