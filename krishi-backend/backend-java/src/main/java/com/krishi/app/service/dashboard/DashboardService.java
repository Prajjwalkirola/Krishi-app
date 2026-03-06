package com.krishi.app.service.dashboard;

import com.krishi.app.model.DiseasePrediction;
import com.krishi.app.model.WeatherLog;
import com.krishi.app.repository.CropRepository;
import com.krishi.app.repository.DiseasePredictionRepository;
import com.krishi.app.repository.TaskRepository;
import com.krishi.app.repository.WeatherLogRepository;
import com.krishi.app.repository.YieldPredictionRepository;
import org.springframework.stereotype.Service;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class DashboardService {

    private final CropRepository cropRepository;
    private final TaskRepository taskRepository;
    private final WeatherLogRepository weatherLogRepository;
    private final DiseasePredictionRepository diseasePredictionRepository;
    private final YieldPredictionRepository yieldPredictionRepository;

    public DashboardService(
            CropRepository cropRepository,
            TaskRepository taskRepository,
            WeatherLogRepository weatherLogRepository,
            DiseasePredictionRepository diseasePredictionRepository,
            YieldPredictionRepository yieldPredictionRepository) {
        this.cropRepository = cropRepository;
        this.taskRepository = taskRepository;
        this.weatherLogRepository = weatherLogRepository;
        this.diseasePredictionRepository = diseasePredictionRepository;
        this.yieldPredictionRepository = yieldPredictionRepository;
    }

    public Map<String, Object> getDashboardSummary() {
        Map<String, Object> response = new HashMap<>();

        long activeCrops = cropRepository.count();
        long pendingTasks = taskRepository.countByStatusIgnoreCase("Pending");

        List<WeatherLog> weatherLogs = weatherLogRepository.findTop10ByOrderByCreatedAtDesc();
        WeatherLog latestWeather = weatherLogs.isEmpty() ? null : weatherLogs.get(0);

        List<DiseasePrediction> diseasePredictions = diseasePredictionRepository.findTop10ByOrderByPredictedAtDesc();
        long healthAlerts = diseasePredictions.stream()
                .filter(d -> d.getDiseaseName() != null && !d.getDiseaseName().equalsIgnoreCase("healthy"))
                .count();

        long predictionsCount = yieldPredictionRepository.count();

        response.put("activeCrops", activeCrops);
        response.put("pendingTasks", pendingTasks);
        response.put("healthAlerts", healthAlerts);
        response.put("yieldPredictions", predictionsCount);

        if (latestWeather != null) {
            Map<String, Object> weather = new HashMap<>();
            weather.put("temperature", latestWeather.getTemperature());
            weather.put("humidity", latestWeather.getHumidity());
            weather.put("rainfall", latestWeather.getRainfall());
            weather.put("windSpeed", latestWeather.getWindSpeed());
            weather.put("location", latestWeather.getLocation());
            response.put("weather", weather);
        } else {
            response.put("weather", Map.of(
                    "temperature", 0,
                    "humidity", 0,
                    "rainfall", 0,
                    "windSpeed", 0,
                    "location", "Unknown"
            ));
        }

        // Backward-compatible key currently used in UI.
        response.put("healthScore", Math.max(0, 100 - (healthAlerts * 10)));
        return response;
    }
}
