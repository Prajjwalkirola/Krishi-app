package com.krishi.app.dto.prediction;

import com.fasterxml.jackson.annotation.JsonAlias;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.util.Map;

public class YieldPredictionDTO {

	@JsonProperty("crop_id")
	@JsonAlias({ "cropId" })
	private Long cropId;

	@JsonProperty("predicted_yield")
	@JsonAlias({ "predictedYield" })
	private double predictedYield;

	@JsonProperty("unit")
	@JsonAlias({ "yield_unit", "yieldUnit" })
	private String unit;

	@JsonProperty("confidence")
	private double confidence;

	@JsonProperty("factors")
	private Map<String, Object> factors;

	@JsonProperty("recommendations")
	private String recommendations;

	public YieldPredictionDTO() {
	}

	public YieldPredictionDTO(Long cropId, double predictedYield) {
		this.cropId = cropId;
		this.predictedYield = predictedYield;
	}

	public Long getCropId() {
		return cropId;
	}

	public void setCropId(Long cropId) {
		this.cropId = cropId;
	}

	public double getPredictedYield() {
		return predictedYield;
	}

	public void setPredictedYield(double predictedYield) {
		this.predictedYield = predictedYield;
	}

	public String getUnit() {
		return unit;
	}

	public void setUnit(String unit) {
		this.unit = unit;
	}

	public double getConfidence() {
		return confidence;
	}

	public void setConfidence(double confidence) {
		this.confidence = confidence;
	}

	public Map<String, Object> getFactors() {
		return factors;
	}

	public void setFactors(Map<String, Object> factors) {
		this.factors = factors;
	}

	public String getRecommendations() {
		return recommendations;
	}

	public void setRecommendations(String recommendations) {
		this.recommendations = recommendations;
	}
}

