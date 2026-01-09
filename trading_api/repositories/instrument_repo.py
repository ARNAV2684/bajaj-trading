"""
In-memory repository for Instrument data.
"""
import logging
from typing import Optional

from trading_api.models.instrument import Instrument

logger = logging.getLogger(__name__)


class InstrumentRepository:
    """
    In-memory storage for instruments using a dictionary.
    Key: symbol (string)
    Value: Instrument object
    """
    
    def __init__(self):
        self._instruments: dict[str, Instrument] = {}
        logger.info("InstrumentRepository initialized")
    
    def add(self, instrument: Instrument) -> Instrument:
        """Add a new instrument to the repository."""
        self._instruments[instrument.symbol] = instrument
        logger.debug(f"Added instrument: {instrument.symbol}")
        return instrument
    
    def get_by_symbol(self, symbol: str) -> Optional[Instrument]:
        """Get an instrument by its symbol."""
        return self._instruments.get(symbol)
    
    def get_all(self) -> list[Instrument]:
        """Get all instruments."""
        return list(self._instruments.values())
    
    def exists(self, symbol: str) -> bool:
        """Check if an instrument exists."""
        return symbol in self._instruments
    
    def exists_on_exchange(self, symbol: str, exchange: str) -> bool:
        """Check if an instrument exists on a specific exchange."""
        instrument = self._instruments.get(symbol)
        if instrument and instrument.exchange == exchange:
            return True
        return False
    
    def update_ltp(self, symbol: str, new_ltp: float) -> Optional[Instrument]:
        """Update the last traded price of an instrument."""
        if symbol in self._instruments:
            instrument = self._instruments[symbol]
            updated = Instrument(
                symbol=instrument.symbol,
                exchange=instrument.exchange,
                instrument_type=instrument.instrument_type,
                last_traded_price=new_ltp
            )
            self._instruments[symbol] = updated
            logger.debug(f"Updated LTP for {symbol}: {new_ltp}")
            return updated
        return None
    
    def clear(self) -> None:
        """Clear all instruments (useful for testing)."""
        self._instruments.clear()
        logger.info("Cleared all instruments")
    
    def count(self) -> int:
        """Get the count of instruments."""
        return len(self._instruments)
