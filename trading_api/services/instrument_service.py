"""
Service layer for Instrument operations.
"""
import logging

from trading_api.models.instrument import Instrument
from trading_api.repositories.instrument_repo import InstrumentRepository

logger = logging.getLogger(__name__)


class InstrumentService:
    """
    Business logic for instrument operations.
    """
    
    def __init__(self, repository: InstrumentRepository):
        self.repository = repository
        logger.info("InstrumentService initialized")
    
    def get_all_instruments(self) -> list[Instrument]:
        """Get all available instruments."""
        instruments = self.repository.get_all()
        logger.debug(f"Fetched {len(instruments)} instruments")
        return instruments
    
    def get_instrument(self, symbol: str) -> Instrument | None:
        """Get a specific instrument by symbol."""
        return self.repository.get_by_symbol(symbol)
    
    def instrument_exists(self, symbol: str) -> bool:
        """Check if an instrument exists."""
        return self.repository.exists(symbol)
    
    def instrument_exists_on_exchange(self, symbol: str, exchange: str) -> bool:
        """Check if an instrument exists on a specific exchange."""
        return self.repository.exists_on_exchange(symbol, exchange)
    
    def get_ltp(self, symbol: str) -> float | None:
        """Get the last traded price for an instrument."""
        instrument = self.repository.get_by_symbol(symbol)
        return instrument.last_traded_price if instrument else None
    
    def add_instrument(self, instrument: Instrument) -> Instrument:
        """Add a new instrument (used for seeding)."""
        return self.repository.add(instrument)
