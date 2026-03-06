package com.krishi.app.service.ai;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Service
public class AIInsightsService {

    private final RestTemplate restTemplate;

    @Value("${ml-service.url:http://localhost:8000}")
    private String mlServiceUrl;

    public AIInsightsService(RestTemplate restTemplate) {
        this.restTemplate = restTemplate;
    }

    public Map<String, Object> getInsights(String pageContext, Map<String, Object> body) {
        String userMessage = "Provide short farming insights for page " + pageContext
                + " using context: " + body.getOrDefault("user_data", Map.of());

        Map<String, Object> request = new HashMap<>();
        request.put("message", userMessage);
        request.put("context", pageContext);

        String aiText;
        try {
            Map<String, Object> response = restTemplate.postForObject(mlServiceUrl + "/ai/chat", request, Map.class);
            Object message = response != null ? response.get("message") : null;
            if (message == null && response != null) {
                message = response.get("response");
            }
            aiText = message != null ? message.toString() : "AI insight unavailable.";
        } catch (Exception ex) {
            aiText = "AI insight unavailable. Please check weather and pending tasks today.";
        }

        return Map.of(
                "page", pageContext,
                "insights", List.of(
                        Map.of(
                                "type", "recommendation",
                                "title", "AI Farming Insight",
                                "message", aiText,
                                "priority", "medium"
                        )
                ),
                "timestamp", LocalDateTime.now().toString(),
                "fallback", false
        );
    }
}
