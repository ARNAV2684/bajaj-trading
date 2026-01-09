"""
Router for Instrument endpoints.
"""
import logging
from typing import List

from fastapi import APIRouter, Depends

from trading_api.models.instrument import Instrument
from trading_api.services.instrument_service import InstrumentService
from trading_api.dependencies import get_instrument_service

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/instruments",
    tags=["Instruments"]
)


@router.get(
    "",
    response_model=List[Instrument],
    summary="Get all instruments",
    description="Returns a list of all tradable instruments with their current LTP."
)
async def get_instruments(
    service: InstrumentService = Depends(get_instrument_service)
) -> List[Instrument]:
    """
    Get all available tradable instruments.
    
    Returns:
        List of instruments with symbol, exchange, type, and last traded price.
    """
    logger.info("GET /api/v1/instruments")
    return service.get_all_instruments()
