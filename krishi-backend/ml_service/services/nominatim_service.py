"""Nominatim (OpenStreetMap) geocoding - FREE, no API key required."""
import requests
from typing import Optional, Tuple

NOMINATIM_URL = "https://nominatim.openstreetmap.org"
HEADERS = {"User-Agent": "KrishiApp/1.0 (Farming Assistant)"}


def geocode(query: str) -> Optional[Tuple[float, float]]:
    """Convert place name to lat, lon."""
    try:
        resp = requests.get(
            f"{NOMINATIM_URL}/search",
            params={"q": query, "format": "json", "limit": 1},
            headers=HEADERS,
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        if data and len(data) > 0:
            return float(data[0]["lat"]), float(data[0]["lon"])
    except Exception:
        pass
    return None


def reverse_geocode(lat: float, lon: float) -> str:
    """Convert lat, lon to human-readable address."""
    try:
        resp = requests.get(
            f"{NOMINATIM_URL}/reverse",
            params={"lat": lat, "lon": lon, "format": "json"},
            headers=HEADERS,
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        addr = data.get("address", {})
        parts = [
            addr.get("village") or addr.get("town") or addr.get("city") or addr.get("county"),
            addr.get("state"),
            addr.get("country"),
        ]
        return ", ".join(p for p in parts if p) or f"{lat:.4f}, {lon:.4f}"
    except Exception:
        return f"{lat:.4f}, {lon:.4f}"
