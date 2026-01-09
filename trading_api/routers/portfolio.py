"""
Router for Portfolio endpoints.
"""
import logging
from typing import List

from fastapi import APIRouter, Depends

from trading_api.models.holding import Holding
from trading_api.services.portfolio_service import PortfolioService
from trading_api.dependencies import get_portfolio_service

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/portfolio",
    tags=["Portfolio"]
)


@router.get(
    "",
    response_model=List[Holding],
    summary="Get portfolio holdings",
    description="Returns a list of all holdings in the portfolio."
)
async def get_portfolio(
    service: PortfolioService = Depends(get_portfolio_service)
) -> List[Holding]:
    """
    Get all portfolio holdings for the user.
    
    Returns:
        List of holdings with symbol, quantity, average price, and current value.
    """
    logger.info("GET /api/v1/portfolio")
    return service.get_all_holdings()
