from fastapi import APIRouter, Query
from typing import Dict, Any, Optional

from services.agmarknet_service import get_commodity_prices

router = APIRouter()


@router.get("/prices")
async def market_prices(
    commodity: Optional[str] = Query(None, description="Filter by commodity name"),
) -> Dict[str, Any]:
    """
    Commodity prices from Agmarknet/data.gov.in.
    Set DATA_GOV_IN_API_KEY in .env for live data (free at data.gov.in).
    """
    return get_commodity_prices(commodity=commodity)
