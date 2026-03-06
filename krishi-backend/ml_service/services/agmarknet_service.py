"""Agmarknet / data.gov.in commodity prices.
API key required from data.gov.in (free): https://data.gov.in
Set DATA_GOV_IN_API_KEY in .env"""
import os
import requests
from typing import Dict, Any, List

DATA_GOV_CATALOG = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
HEADERS = {"Accept": "application/json", "User-Agent": "KrishiApp/1.0"}


def get_commodity_prices(api_key: str = None, commodity: str = None) -> Dict[str, Any]:
    """
    Fetch commodity prices from data.gov.in (Agmarknet data).
    Requires API key from https://data.gov.in (free registration).
    """
    key = api_key or os.getenv("DATA_GOV_IN_API_KEY", "")
    if not key:
        return _fallback_prices(commodity)

    params = {
        "api-key": key,
        "format": "json",
        "limit": 50,
    }
    if commodity:
        params["filters[commodity]"] = commodity

    try:
        resp = requests.get(DATA_GOV_CATALOG, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        records = data.get("records", [])
        return {"prices": records, "source": "data.gov.in", "count": len(records)}
    except Exception as e:
        return _fallback_prices(commodity, str(e))


def _fallback_prices(commodity: str = None, error: str = None) -> Dict[str, Any]:
    """Fallback when API key not set or request fails."""
    sample = [
        {"commodity": "Wheat", "modal_price": 2200, "min_price": 2100, "max_price": 2300, "market": "Sample"},
        {"commodity": "Rice", "modal_price": 1800, "min_price": 1700, "max_price": 1900, "market": "Sample"},
        {"commodity": "Cotton", "modal_price": 6500, "min_price": 6200, "max_price": 6800, "market": "Sample"},
        {"commodity": "Soybean", "modal_price": 4100, "min_price": 3900, "max_price": 4300, "market": "Sample"},
        {"commodity": "Corn", "modal_price": 1950, "min_price": 1850, "max_price": 2050, "market": "Sample"},
        {"commodity": "Mustard", "modal_price": 5200, "min_price": 5000, "max_price": 5400, "market": "Sample"},
    ]
    if commodity:
        sample = [r for r in sample if commodity.lower() in r.get("commodity", "").lower()] or sample[:3]
    return {
        "prices": sample,
        "source": "fallback",
        "count": len(sample),
        "note": "Set DATA_GOV_IN_API_KEY for live Agmarknet data" if not os.getenv("DATA_GOV_IN_API_KEY") else (error or ""),
    }
