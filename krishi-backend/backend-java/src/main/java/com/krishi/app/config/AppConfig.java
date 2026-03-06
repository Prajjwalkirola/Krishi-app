package com.krishi.app.config;

import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@ConfigurationProperties(prefix = "app")
public class AppConfig {
    
    private String baseUrl;
    private Weather weather = new Weather();
    private Ai ai = new Ai();
    private Google google = new Google();
    private MlService mlService = new MlService();
    
    public static class Weather {
        private String apiKey;
        private String baseUrl;
        
        public String getApiKey() { return apiKey; }
        public void setApiKey(String apiKey) { this.apiKey = apiKey; }
        public String getBaseUrl() { return baseUrl; }
        public void setBaseUrl(String baseUrl) { this.baseUrl = baseUrl; }
    }
    
    public static class Ai {
        private String apiKey;
        private String model;
        
        public String getApiKey() { return apiKey; }
        public void setApiKey(String apiKey) { this.apiKey = apiKey; }
        public String getModel() { return model; }
        public void setModel(String model) { this.model = model; }
    }
    
    public static class Google {
        private String speechApiKey;
        private String ttsApiKey;
        
        public String getSpeechApiKey() { return speechApiKey; }
        public void setSpeechApiKey(String speechApiKey) { this.speechApiKey = speechApiKey; }
        public String getTtsApiKey() { return ttsApiKey; }
        public void setTtsApiKey(String ttsApiKey) { this.ttsApiKey = ttsApiKey; }
    }
    
    public static class MlService {
        private String url;
        
        public String getUrl() { return url; }
        public void setUrl(String url) { this.url = url; }
    }
    
    // Getters and setters
    public String getBaseUrl() { return baseUrl; }
    public void setBaseUrl(String baseUrl) { this.baseUrl = baseUrl; }
    public Weather getWeather() { return weather; }
    public void setWeather(Weather weather) { this.weather = weather; }
    public Ai getAi() { return ai; }
    public void setAi(Ai ai) { this.ai = ai; }
    public Google getGoogle() { return google; }
    public void setGoogle(Google google) { this.google = google; }
    public MlService getMlService() { return mlService; }
    public void setMlService(MlService mlService) { this.mlService = mlService; }
}
