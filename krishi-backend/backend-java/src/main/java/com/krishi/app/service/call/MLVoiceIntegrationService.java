package com.krishi.app.service.call;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.web.util.UriComponentsBuilder;
import java.util.Map;
import java.util.HashMap;

@Service
public class MLVoiceIntegrationService {
    
    @Value("${ml-service.url}")
    private String mlServiceUrl;
    
    private final WebClient webClient;
    
    public MLVoiceIntegrationService(WebClient.Builder webClientBuilder) {
        this.webClient = webClientBuilder.build();
    }
    
    public String processVoiceQuery(String text, String language, Map<String, Object> farmerContext) {
        try {
            Map<String, Object> request = new HashMap<>();
            request.put("text", text);
            request.put("language", language);
            request.put("farmer_context", farmerContext);
            
            Map<String, Object> response = webClient.post()
                .uri(mlServiceUrl + "/voice/process-query")
                .bodyValue(request)
                .retrieve()
                .bodyToMono(Map.class)
                .block();
            
            if (response == null) {
                return "Unable to process query";
            }
            Object message = response.get("response");
            return message != null ? message.toString() : "Unable to process query";
        } catch (Exception e) {
            return "I'm having trouble processing your request. Please try again.";
        }
    }
    
    public String translateText(String text, String sourceLang, String targetLang) {
        try {
            String uri = UriComponentsBuilder.fromHttpUrl(mlServiceUrl + "/voice/translate")
                    .queryParam("text", text)
                    .queryParam("source_lang", sourceLang)
                    .queryParam("target_lang", targetLang)
                    .toUriString();

            Map<String, Object> response = webClient.post()
                .uri(uri)
                .retrieve()
                .bodyToMono(Map.class)
                .block();
            
            if (response == null) {
                return text;
            }
            Object translated = response.get("translated_text");
            return translated != null ? translated.toString() : text;
        } catch (Exception e) {
            return text;
        }
    }
}
