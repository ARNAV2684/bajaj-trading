"""
Order Models.

Contains request/response models for order operations including
placing orders, viewing order details, and order responses.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from trading_api.enums import OrderType, OrderStyle, OrderStatus


class PlaceOrderRequest(BaseModel):
    """Request payload for placing a new order."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "symbol": "RELIANCE",
                "exchange": "NSE",
                "order_type": "BUY",
                "order_style": "MARKET",
                "quantity": 10,
                "price": None,
            }
        }
    )

    symbol: str = Field(..., description="Symbol of the instrument")
    exchange: str = Field(..., description="Exchange (NSE, BSE)")
    order_type: OrderType = Field(..., description="BUY or SELL")
    order_style: OrderStyle = Field(..., description="MARKET or LIMIT")
    quantity: int = Field(..., gt=0, description="Quantity to trade (must be > 0)")
    price: Optional[float] = Field(None, description="Price for LIMIT orders")

    @field_validator("price")
    @classmethod
    def validate_price_for_limit(cls, v, info):
        """Price must be positive for LIMIT orders."""
        if v is not None and v <= 0:
            raise ValueError("Price must be greater than 0")
        return v


class Order(BaseModel):
    """Represents an order in the system."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "order_id": "ORD-000001",
                "symbol": "RELIANCE",
                "exchange": "NSE",
                "order_type": "BUY",
                "order_style": "MARKET",
                "quantity": 10,
                "price": None,
                "status": "EXECUTED",
                "executed_price": 2450.50,
                "created_at": "2026-01-08T10:30:00",
                "updated_at": "2026-01-08T10:30:01",
            }
        }
    )

    order_id: str = Field(..., description="Unique order identifier")
    symbol: str = Field(..., description="Symbol of the instrument")
    exchange: str = Field(..., description="Exchange")
    order_type: OrderType = Field(..., description="BUY or SELL")
    order_style: OrderStyle = Field(..., description="MARKET or LIMIT")
    quantity: int = Field(..., description="Order quantity")
    price: Optional[float] = Field(None, description="Limit price (if applicable)")
    status: OrderStatus = Field(..., description="Current order status")
    executed_price: Optional[float] = Field(None, description="Execution price (if executed)")
    created_at: datetime = Field(..., description="Order creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")


class OrderResponse(BaseModel):
    """Response after placing an order."""
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "order_id": "ORD-000001",
                "status": "EXECUTED",
                "message": "Order executed successfully at price 2450.50",
            }
        }
    )

    order_id: str
    status: OrderStatus
    message: str
