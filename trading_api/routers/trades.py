"""
Router for Trade endpoints.
"""
import logging
from typing import List

from fastapi import APIRouter, Depends

from trading_api.models.trade import Trade
from trading_api.services.trade_service import TradeService
from trading_api.dependencies import get_trade_service

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/trades",
    tags=["Trades"]
)


@router.get(
    "",
    response_model=List[Trade],
    summary="Get all trades",
    description="Returns a list of all executed trades."
)
async def get_trades(
    service: TradeService = Depends(get_trade_service)
) -> List[Trade]:
    """
    Get all executed trades for the user.
    
    Returns:
        List of trades with trade ID, order ID, symbol, side, quantity,
        executed price, and execution timestamp.
    """
    logger.info("GET /api/v1/trades")
    return service.get_all_trades()
