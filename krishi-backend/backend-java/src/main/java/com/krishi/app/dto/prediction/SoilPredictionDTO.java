package com.krishi.app.dto.prediction;

import com.fasterxml.jackson.annotation.JsonAlias;
import com.fasterxml.jackson.annotation.JsonProperty;

public class SoilPredictionDTO {

    @JsonProperty("ph_level")
    @JsonAlias({ "phLevel", "ph" })
    private double phLevel;

    @JsonProperty("nitrogen")
    @JsonAlias({ "N" })
    private double nitrogen;

    @JsonProperty("phosphorus")
    @JsonAlias({ "P" })
    private double phosphorus;

    @JsonProperty("potassium")
    @JsonAlias({ "K" })
    private double potassium;

    @JsonProperty("organic_matter")
    @JsonAlias({ "organicMatter", "organic_carbon" })
    private double organicMatter;

    @JsonProperty("soil_type")
    @JsonAlias({ "soilType", "fertility_class", "soil_texture" })
    private String soilType;

    @JsonProperty("moisture")
    private double moisture;

    @JsonProperty("soil_health_score")
    @JsonAlias({ "soilHealthScore" })
    private double soilHealthScore;

    @JsonProperty("recommendations")
    private String recommendations;

    @JsonProperty("confidence")
    private double confidence;

    public SoilPredictionDTO() {
    }

    public double getPhLevel() {
        return phLevel;
    }

    public void setPhLevel(double phLevel) {
        this.phLevel = phLevel;
    }

    public double getNitrogen() {
        return nitrogen;
    }

    public void setNitrogen(double nitrogen) {
        this.nitrogen = nitrogen;
    }

    public double getPhosphorus() {
        return phosphorus;
    }

    public void setPhosphorus(double phosphorus) {
        this.phosphorus = phosphorus;
    }

    public double getPotassium() {
        return potassium;
    }

    public void setPotassium(double potassium) {
        this.potassium = potassium;
    }

    public double getOrganicMatter() {
        return organicMatter;
    }

    public void setOrganicMatter(double organicMatter) {
        this.organicMatter = organicMatter;
    }

    public String getSoilType() {
        return soilType;
    }

    public void setSoilType(String soilType) {
        this.soilType = soilType;
    }

    public double getMoisture() {
        return moisture;
    }

    public void setMoisture(double moisture) {
        this.moisture = moisture;
    }

    public double getSoilHealthScore() {
        return soilHealthScore;
    }

    public void setSoilHealthScore(double soilHealthScore) {
        this.soilHealthScore = soilHealthScore;
    }

    public String getRecommendations() {
        return recommendations;
    }

    public void setRecommendations(String recommendations) {
        this.recommendations = recommendations;
    }

    public double getConfidence() {
        return confidence;
    }

    public void setConfidence(double confidence) {
        this.confidence = confidence;
    }
}
