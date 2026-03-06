package com.krishi.app.service.call;

import com.krishi.app.model.*;
import com.krishi.app.repository.*;
import com.krishi.app.service.chat.ChatService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import java.util.Map;
import java.util.HashMap;

@Service
public class AIAdvisorService {
    
    @Autowired
    private ChatService chatService;
    
    @Autowired
    private MLVoiceIntegrationService mlVoiceService;
    
    @Autowired
    private VoiceQueryRepository voiceQueryRepository;
    
    @Autowired
    private FarmerRepository farmerRepository;
    
    @Value("${ai.service.api-key:}")
    private String aiApiKey;
    
    private final WebClient webClient;
    
    public AIAdvisorService(WebClient.Builder webClientBuilder) {
        this.webClient = webClientBuilder.build();
    }
    
    /**
     * Process voice query and get AI response
     */
    public String processVoiceQuery(String query, Long farmerId, String language) {
        try {
            // Get farmer context
            String context = getFarmerContext(farmerId);
            
            // Build prompt with context
            String prompt = buildPrompt(query, context, language);
            
            // Get AI response (using existing ChatService)
            String response = getAIResponse(prompt);
            
            // Save voice query
            saveVoiceQuery(query, response, farmerId);
            
            // Translate to local language if needed
            if (language.equals("hi")) {
                response = translateToHindi(response);
            }
            
            return response;
            
        } catch (Exception e) {
            return getDefaultResponse(language);
        }
    }
    
    private String getFarmerContext(Long farmerId) {
        if (farmerId == null) return "";
        
        return farmerRepository.findById(farmerId)
            .map(farmer -> {
                StringBuilder context = new StringBuilder();
                context.append("Farmer location: ").append(farmer.getLocation()).append(". ");
                // Add crop info, soil type, etc.
                return context.toString();
            })
            .orElse("");
    }
    
    private String buildPrompt(String query, String context, String language) {
        return "You are an agricultural expert helping Indian farmers. " +
               "Context: " + context + " " +
               "Farmer question: " + query + " " +
               "Provide a concise, practical answer in simple " + 
               (language.equals("hi") ? "Hindi" : "English") + ".";
    }
    
    private String getAIResponse(String prompt) {
        try {
            // Use ML service for voice query processing
            Map<String, Object> context = new HashMap<>();
            return mlVoiceService.processVoiceQuery(prompt, "en", context);
        } catch (Exception e) {
            return "I apologize, but I'm having trouble processing your request right now.";
        }
    }
    
    private void saveVoiceQuery(String query, String response, Long farmerId) {
        VoiceQuery voiceQuery = new VoiceQuery();
        voiceQuery.setTranscribedText(query);
        voiceQuery.setAiResponse(response);
        voiceQuery.setQueryType("AI_ADVISOR");
        voiceQuery.setConfidence(0.9f);
        
        if (farmerId != null) {
            farmerRepository.findById(farmerId).ifPresent(voiceQuery::setFarmer);
        }
        
        voiceQueryRepository.save(voiceQuery);
    }
    
    private String translateToHindi(String text) {
        // Implement translation API integration
        // For now, return as-is
        return text;
    }
    
    private String getDefaultResponse(String language) {
        if (language.equals("hi")) {
            return "क्षमा करें, मैं अभी आपकी मदद नहीं कर सकता। कृपया बाद में पुनः प्रयास करें।";
        }
        return "Sorry, I cannot help you right now. Please try again later.";
    }
    
    /**
     * Get disease diagnosis from voice description
     */
    public String diagnoseDiseaseFromVoice(String symptoms, Long farmerId) {
        String prompt = "Farmer describes crop symptoms: " + symptoms + 
                       ". Identify possible disease and suggest treatment.";
        return getAIResponse(prompt);
    }
    
    /**
     * Get crop recommendation based on voice query
     */
    public String recommendCrop(String query, Long farmerId) {
        String context = getFarmerContext(farmerId);
        String prompt = "Based on: " + context + " and farmer query: " + query + 
                       ", recommend suitable crops.";
        return getAIResponse(prompt);
    }
}
