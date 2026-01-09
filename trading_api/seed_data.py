"""
Seed Data for the Trading API.

This module provides initial instrument data that is loaded when the
application starts. It includes 15 sample instruments representing
Indian stocks and ETFs across NSE and BSE exchanges.

Note: In a production environment, this data would come from a
      market data provider or database.
"""

import logging

from trading_api.models.instrument import Instrument
from trading_api.services.instrument_service import InstrumentService

logger = logging.getLogger(__name__)


# Sample instrument data representing Indian stocks and ETFs
SEED_INSTRUMENTS = [
    # Large Cap NSE Stocks
    Instrument(symbol="RELIANCE", exchange="NSE", instrument_type="EQUITY", last_traded_price=2450.75),
    Instrument(symbol="TCS", exchange="NSE", instrument_type="EQUITY", last_traded_price=3890.50),
    Instrument(symbol="HDFCBANK", exchange="NSE", instrument_type="EQUITY", last_traded_price=1650.25),
    Instrument(symbol="INFY", exchange="NSE", instrument_type="EQUITY", last_traded_price=1520.00),
    Instrument(symbol="ICICIBANK", exchange="NSE", instrument_type="EQUITY", last_traded_price=1085.30),
    Instrument(symbol="HINDUNILVR", exchange="NSE", instrument_type="EQUITY", last_traded_price=2580.00),
    Instrument(symbol="SBIN", exchange="NSE", instrument_type="EQUITY", last_traded_price=625.45),
    Instrument(symbol="BHARTIARTL", exchange="NSE", instrument_type="EQUITY", last_traded_price=1420.80),
    Instrument(symbol="KOTAKBANK", exchange="NSE", instrument_type="EQUITY", last_traded_price=1780.60),
    Instrument(symbol="ITC", exchange="NSE", instrument_type="EQUITY", last_traded_price=465.25),
    # BSE Stocks
    Instrument(symbol="WIPRO", exchange="BSE", instrument_type="EQUITY", last_traded_price=485.70),
    Instrument(symbol="TATAMOTORS", exchange="BSE", instrument_type="EQUITY", last_traded_price=780.35),
    Instrument(symbol="MARUTI", exchange="BSE", instrument_type="EQUITY", last_traded_price=10250.00),
    # ETFs
    Instrument(symbol="NIFTYBEES", exchange="NSE", instrument_type="ETF", last_traded_price=245.50),
    Instrument(symbol="BANKBEES", exchange="NSE", instrument_type="ETF", last_traded_price=485.75),
]


def seed_instruments(instrument_service: InstrumentService) -> int:
    """
    Seed the instrument repository with sample data.
    
    This function is called during application startup to populate
    the in-memory database with tradable instruments.
    
    Args:
        instrument_service: The instrument service instance to add instruments to.
    
    Returns:
        Number of instruments seeded.
    """
    for instrument in SEED_INSTRUMENTS:
        instrument_service.add_instrument(instrument)
        logger.debug(f"Seeded instrument: {instrument.symbol}")
    
    count = len(SEED_INSTRUMENTS)
    logger.info(f"Seeded {count} instruments")
    return count
