"""
Instrument Model.

Represents a tradable security available on the platform.
"""

from pydantic import BaseModel, ConfigDict, Field


class Instrument(BaseModel):
    """
    Represents a tradable instrument/security.
    
    Attributes:
        symbol: Unique identifier for the instrument (e.g., "RELIANCE", "TCS")
        exchange: Exchange where the instrument is traded (e.g., "NSE", "BSE")
        instrument_type: Type of instrument (e.g., "EQUITY", "ETF")
        last_traded_price: Last traded price (LTP) of the instrument
    """
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "symbol": "RELIANCE",
                "exchange": "NSE",
                "instrument_type": "EQUITY",
                "last_traded_price": 2450.50,
            }
        }
    )

    symbol: str = Field(..., description="Unique symbol of the instrument")
    exchange: str = Field(..., description="Exchange (NSE, BSE)")
    instrument_type: str = Field(..., description="Type of instrument (EQUITY, ETF)")
    last_traded_price: float = Field(..., ge=0, description="Last traded price")
