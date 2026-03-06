package com.krishi.app.controller;

import com.krishi.app.service.ai.AIInsightsService;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/ai")
public class AIController {

    private final AIInsightsService aiInsightsService;

    public AIController(AIInsightsService aiInsightsService) {
        this.aiInsightsService = aiInsightsService;
    }

    @PostMapping("/insights/{pageContext}")
    public Map<String, Object> getInsights(
            @PathVariable String pageContext,
            @RequestBody Map<String, Object> request) {
        return aiInsightsService.getInsights(pageContext, request);
    }
}
