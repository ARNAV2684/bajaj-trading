"""
Trade Model.

Represents an executed trade resulting from an order.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from trading_api.enums import OrderType


class Trade(BaseModel):
    """
    Represents an executed trade.
    
    Created when an order is executed (either MARKET or LIMIT condition met).
    """
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "trade_id": "TRD-000001",
                "order_id": "ORD-000001",
                "symbol": "RELIANCE",
                "side": "BUY",
                "quantity": 10,
                "executed_price": 2450.50,
                "executed_at": "2026-01-08T10:30:01",
            }
        }
    )

    trade_id: str = Field(..., description="Unique trade identifier")
    order_id: str = Field(..., description="Associated order ID")
    symbol: str = Field(..., description="Instrument symbol")
    side: OrderType = Field(..., description="BUY or SELL")
    quantity: int = Field(..., description="Traded quantity")
    executed_price: float = Field(..., description="Execution price")
    executed_at: datetime = Field(..., description="Execution timestamp")
