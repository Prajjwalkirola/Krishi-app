package com.krishi.app.dto.prediction;

import com.fasterxml.jackson.annotation.JsonAlias;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.List;
import java.util.Map;

public class WeatherPredictionDTO {

    @JsonProperty("temperature")
    private double temperature;

    @JsonProperty("humidity")
    private double humidity;

    @JsonProperty("precipitation")
    @JsonAlias({ "rainfall" })
    private double precipitation;

    @JsonProperty("wind_speed")
    @JsonAlias({ "windSpeed" })
    private double windSpeed;

    @JsonProperty("condition")
    @JsonAlias({ "weather_condition" })
    private String condition;

    @JsonProperty("forecast")
    private List<Map<String, Object>> forecast;

    @JsonProperty("confidence")
    private double confidence;

    public WeatherPredictionDTO() {
    }

    public double getTemperature() {
        return temperature;
    }

    public void setTemperature(double temperature) {
        this.temperature = temperature;
    }

    public double getHumidity() {
        return humidity;
    }

    public void setHumidity(double humidity) {
        this.humidity = humidity;
    }

    public double getPrecipitation() {
        return precipitation;
    }

    public void setPrecipitation(double precipitation) {
        this.precipitation = precipitation;
    }

    public double getWindSpeed() {
        return windSpeed;
    }

    public void setWindSpeed(double windSpeed) {
        this.windSpeed = windSpeed;
    }

    public List<Map<String, Object>> getForecast() {
        return forecast;
    }

    public void setForecast(List<Map<String, Object>> forecast) {
        this.forecast = forecast;
    }

    public String getCondition() {
        return condition;
    }

    public void setCondition(String condition) {
        this.condition = condition;
    }

    public double getConfidence() {
        return confidence;
    }

    public void setConfidence(double confidence) {
        this.confidence = confidence;
    }
}
