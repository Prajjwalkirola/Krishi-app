"""SoilGrids API - FREE soil data, no API key. Fair use: 5 calls/min."""
import requests
from typing import Dict, Any

SOILGRIDS_URL = "https://rest.isric.org/soilgrids/v2.0/properties/query"


def _parse_layer_value(layer: dict) -> float:
    """Extract mean value from SoilGrids layer. Values often need scaling."""
    try:
        depths = layer.get("depths", [{}])
        val = depths[0].get("values", {}).get("mean")
        return float(val) if val is not None else 0
    except (IndexError, KeyError, TypeError):
        return 0


def get_soil_data(lat: float, lon: float) -> Dict[str, Any]:
    """
    Fetch soil properties from SoilGrids for given coordinates.
    Returns pH, organic carbon, clay/sand/silt, nitrogen, etc.
    """
    params = {
        "lat": lat,
        "lon": lon,
        "properties": "phh2o,oc,sand,silt,clay,n_total",
        "depths": "0-5cm",
        "value": "mean",
    }
    try:
        resp = requests.get(SOILGRIDS_URL, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        result = {"ph": 6.5, "organic_carbon": 0, "sand": 0, "silt": 0, "clay": 0, "nitrogen": 0, "soil_texture": "Unknown"}

        for layer in data.get("properties", {}).get("layers", []):
            name = layer.get("name", "").lower()
            val = _parse_layer_value(layer)
            if "phh2o" in name:
                result["ph"] = round(val / 10.0 if val else 6.5, 1)
            elif name in ("soc", "oc"):
                result["organic_carbon"] = round(val / 10.0 if val else 0, 1)
            elif "sand" in name:
                result["sand"] = int(val) if val else 0
            elif "silt" in name:
                result["silt"] = int(val) if val else 0
            elif "clay" in name:
                result["clay"] = int(val) if val else 0
            elif "n_total" in name or "nitrogen" in name:
                result["nitrogen"] = round(val / 100.0 if val else 0, 2)

        s, si, c = result["sand"], result["silt"], result["clay"]
        if s or si or c:
            if c > 40:
                result["soil_texture"] = "Clay"
            elif s > 65:
                result["soil_texture"] = "Sandy"
            elif si > 50:
                result["soil_texture"] = "Silty"
            else:
                result["soil_texture"] = "Loamy"

        result["source"] = "SoilGrids"
        return result
    except Exception as e:
        return {
            "ph": 6.5,
            "organic_carbon": 0,
            "sand": 0,
            "silt": 0,
            "clay": 0,
            "nitrogen": 0,
            "soil_texture": "Unknown",
            "source": "fallback",
            "error": str(e),
        }
