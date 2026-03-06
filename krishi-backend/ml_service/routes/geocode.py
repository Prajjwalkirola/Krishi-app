"""Nominatim geocoding - FREE."""
from fastapi import APIRouter, Query
from typing import Optional

from services.nominatim_service import geocode, reverse_geocode

router = APIRouter()


@router.get("/search")
async def search_location(q: str = Query(...)):
    """Convert place name to lat, lon."""
    coords = geocode(q)
    if coords:
        return {"lat": coords[0], "lon": coords[1]}
    return {"error": "Location not found"}


@router.get("/reverse")
async def reverse_location(lat: float = Query(...), lon: float = Query(...)):
    """Convert lat, lon to address."""
    return {"address": reverse_geocode(lat, lon)}
