"""
Service layer for Portfolio operations.
"""
import logging

from trading_api.models.holding import Holding
from trading_api.repositories.portfolio_repo import PortfolioRepository
from trading_api.services.instrument_service import InstrumentService

logger = logging.getLogger(__name__)


class PortfolioService:
    """
    Business logic for portfolio/holdings operations.
    """
    
    def __init__(self, repository: PortfolioRepository, 
                 instrument_service: InstrumentService):
        self.repository = repository
        self.instrument_service = instrument_service
        logger.info("PortfolioService initialized")
    
    def get_all_holdings(self) -> list[Holding]:
        """
        Get all holdings with updated current values.
        """
        # Update current values based on latest LTPs
        self.repository.update_current_values(self.instrument_service.get_ltp)
        holdings = self.repository.get_all()
        logger.debug(f"Fetched {len(holdings)} holdings")
        return holdings
    
    def get_holding(self, symbol: str) -> Holding | None:
        """Get holding for a specific symbol."""
        return self.repository.get_by_symbol(symbol)
    
    def has_sufficient_holdings(self, symbol: str, quantity: int) -> bool:
        """Check if user has sufficient holdings to sell."""
        return self.repository.has_sufficient_quantity(symbol, quantity)
    
    def add_holding(self, symbol: str, quantity: int, 
                    executed_price: float) -> Holding:
        """
        Add or update holding after a BUY order execution.
        """
        ltp = self.instrument_service.get_ltp(symbol) or executed_price
        holding = self.repository.add_holding(symbol, quantity, executed_price, ltp)
        logger.info(f"Added holding: {symbol}, qty={quantity}")
        return holding
    
    def reduce_holding(self, symbol: str, quantity: int) -> Holding | None:
        """
        Reduce holding after a SELL order execution.
        """
        ltp = self.instrument_service.get_ltp(symbol) or 0
        holding = self.repository.reduce_holding(symbol, quantity, ltp)
        if holding:
            logger.info(f"Reduced holding: {symbol}, sold qty={quantity}")
        return holding
