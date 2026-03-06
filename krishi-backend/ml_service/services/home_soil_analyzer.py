"""
Home Soil Analyzer - analyzes farmer's DIY soil test results.
Uses rule-based logic + optional ML for soil health scoring.
No external API keys required.
"""
import numpy as np
from typing import Dict, Any
from schemas.home_soil_schema import (
    HomeSoilTestInput,
    HomeSoilTestResponse,
    NutrientLevel,
    SoilTexture,
    MoistureLevel,
)


# Map nutrient level to numeric for scoring (0-100)
NUTRIENT_SCORES = {NutrientLevel.low: 30, NutrientLevel.medium: 65, NutrientLevel.high: 95}

# Optimal pH range for most crops
OPTIMAL_PH_LOW, OPTIMAL_PH_HIGH = 6.0, 7.5


def _ph_score(ph: float) -> tuple[float, str]:
    """Score pH and return status."""
    if ph < 5.0:
        return 25, "Highly acidic - needs lime application"
    if ph < 6.0:
        return 55, "Acidic - consider adding lime"
    if 6.0 <= ph <= 7.5:
        return 95, "Optimal for most crops"
    if ph <= 8.5:
        return 60, "Alkaline - consider sulfur or organic matter"
    return 30, "Highly alkaline - soil amendment needed"


def _texture_score(texture: SoilTexture) -> float:
    """Texture affects drainage and fertility."""
    scores = {
        SoilTexture.loamy: 90,
        SoilTexture.silty: 75,
        SoilTexture.clay: 60,
        SoilTexture.sandy: 50,
    }
    return scores.get(texture, 60)


def _moisture_score(moisture: MoistureLevel) -> float:
    """Moisture at test time."""
    scores = {MoistureLevel.moist: 90, MoistureLevel.dry: 60, MoistureLevel.wet: 70}
    return scores.get(moisture, 70)


def _compute_deficiencies(input_data: HomeSoilTestInput) -> list[str]:
    """Identify nutrient deficiencies."""
    deficiencies = []
    if input_data.nitrogen == NutrientLevel.low:
        deficiencies.append("Nitrogen deficiency - plants may show yellowing leaves")
    if input_data.phosphorus == NutrientLevel.low:
        deficiencies.append("Phosphorus deficiency - poor root development")
    if input_data.potassium == NutrientLevel.low:
        deficiencies.append("Potassium deficiency - weak stems, poor disease resistance")
    if input_data.ph < 5.5:
        deficiencies.append("Low pH reduces nutrient availability")
    if input_data.ph > 8.0:
        deficiencies.append("High pH can lock up iron and phosphorus")
    return deficiencies


def _generate_recommendations(input_data: HomeSoilTestInput, deficiencies: list) -> list[str]:
    """Generate actionable recommendations."""
    recs = []
    ph = input_data.ph

    if ph < 5.5:
        recs.append("Apply agricultural lime (2-4 tons/ha) to raise pH. Retest after 3 months.")
    elif ph > 8.0:
        recs.append("Add elemental sulfur or gypsum to lower pH. Use acidifying organic matter.")

    if input_data.nitrogen == NutrientLevel.low:
        recs.append("Apply urea or ammonium sulfate. Use green manure (legumes) for organic option.")
    elif input_data.nitrogen == NutrientLevel.high:
        recs.append("Avoid excess nitrogen - can cause lodging. Use split application.")

    if input_data.phosphorus == NutrientLevel.low:
        recs.append("Apply DAP or SSP at sowing. Phosphorus is less mobile - place near roots.")
    if input_data.potassium == NutrientLevel.low:
        recs.append("Apply muriate of potash (MOP) or potassium sulfate.")

    if input_data.soil_texture == SoilTexture.clay:
        recs.append("Add organic compost to improve drainage and structure.")
    if input_data.soil_texture == SoilTexture.sandy:
        recs.append("Add organic matter frequently - sandy soil leaches nutrients quickly.")

    if input_data.moisture == MoistureLevel.dry:
        recs.append("Irrigate before testing for accurate results. Consider mulching.")
    if input_data.moisture == MoistureLevel.wet:
        recs.append("Avoid working wet soil - can cause compaction.")

    recs.append("Retest soil every 1-2 years to track improvements.")
    return recs


def _fertilizer_advice(input_data: HomeSoilTestInput) -> list[str]:
    """Specific fertilizer recommendations."""
    advice = []
    n, p, k = input_data.nitrogen, input_data.phosphorus, input_data.potassium

    if n == NutrientLevel.low:
        advice.append("N: Urea 50-100 kg/ha or compost 5-10 tons/ha")
    if p == NutrientLevel.low:
        advice.append("P: DAP 50-75 kg/ha or SSP 100-150 kg/ha")
    if k == NutrientLevel.low:
        advice.append("K: MOP 25-50 kg/ha at planting")

    if all(x != NutrientLevel.low for x in [n, p, k]):
        advice.append("NPK balanced - use 19:19:19 or 20:20:20 as maintenance dose")
        advice.append("Focus on organic matter - compost or FYM 5-10 tons/ha")

    crop = input_data.crop_name or "general crops"
    advice.append(f"For {crop}: Apply fertilizers in split doses during growth stages")
    return advice


def analyze_home_soil(input_data: HomeSoilTestInput) -> HomeSoilTestResponse:
    """
    Analyze home soil test results and return condition + recommendations.
    No ML model or API key needed - uses agricultural science rules.
    """
    ph_score_val, ph_status = _ph_score(input_data.ph)
    n_score = NUTRIENT_SCORES[input_data.nitrogen]
    p_score = NUTRIENT_SCORES[input_data.phosphorus]
    k_score = NUTRIENT_SCORES[input_data.potassium]
    texture_score = _texture_score(input_data.soil_texture)
    moisture_score = _moisture_score(input_data.moisture)

    # Weighted overall score (pH and NPK most important)
    weights = {"ph": 0.25, "npk": 0.4, "texture": 0.2, "moisture": 0.15}
    npk_avg = (n_score + p_score + k_score) / 3
    soil_health_score = (
        ph_score_val * weights["ph"]
        + npk_avg * weights["npk"]
        + texture_score * weights["texture"]
        + moisture_score * weights["moisture"]
    )
    soil_health_score = round(min(100, max(0, soil_health_score)), 1)

    # Fertility class
    if soil_health_score >= 75:
        fertility_class = "Excellent"
    elif soil_health_score >= 60:
        fertility_class = "Good"
    elif soil_health_score >= 45:
        fertility_class = "Moderate"
    else:
        fertility_class = "Poor"

    nutrient_summary = {
        "nitrogen": {"level": input_data.nitrogen.value, "status": "adequate" if input_data.nitrogen != NutrientLevel.low else "deficient"},
        "phosphorus": {"level": input_data.phosphorus.value, "status": "adequate" if input_data.phosphorus != NutrientLevel.low else "deficient"},
        "potassium": {"level": input_data.potassium.value, "status": "adequate" if input_data.potassium != NutrientLevel.low else "deficient"},
    }

    deficiencies = _compute_deficiencies(input_data)
    recommendations = _generate_recommendations(input_data, deficiencies)
    fertilizer_advice = _fertilizer_advice(input_data)

    # Confidence based on input completeness
    confidence = 0.88 if input_data.crop_name else 0.82

    return HomeSoilTestResponse(
        soil_health_score=soil_health_score,
        fertility_class=fertility_class,
        ph_status=ph_status,
        nutrient_summary=nutrient_summary,
        deficiencies=deficiencies,
        recommendations=recommendations,
        fertilizer_advice=fertilizer_advice,
        confidence=confidence,
    )
