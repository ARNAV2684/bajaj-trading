"""
Holding Model.

Represents a portfolio position/holding for the user.
"""

from pydantic import BaseModel, ConfigDict, Field


class Holding(BaseModel):
    """
    Represents a portfolio holding/position.
    
    Attributes:
        symbol: Instrument symbol
        quantity: Number of shares held
        average_price: Weighted average purchase price
        current_value: Current market value (quantity * LTP)
    """
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "symbol": "RELIANCE",
                "quantity": 10,
                "average_price": 2400.00,
                "current_value": 24505.00,
            }
        }
    )

    symbol: str = Field(..., description="Instrument symbol")
    quantity: int = Field(..., ge=0, description="Quantity held")
    average_price: float = Field(..., ge=0, description="Weighted average price")
    current_value: float = Field(..., ge=0, description="Current market value")
