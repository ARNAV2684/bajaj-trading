"""
SDK Data Models for the Trading API Client.

This module contains dataclass models that mirror the API response structures,
providing type-safe access to trading data.

Note: These models are independent from the API models to allow
      the SDK to be distributed separately.
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class OrderType(str, Enum):
    """Type of order - BUY or SELL"""
    BUY = "BUY"
    SELL = "SELL"


class OrderStyle(str, Enum):
    """Style of order - MARKET or LIMIT"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"


class OrderStatus(str, Enum):
    """Status of an order"""
    NEW = "NEW"
    PLACED = "PLACED"
    EXECUTED = "EXECUTED"
    CANCELLED = "CANCELLED"


@dataclass
class Instrument:
    """Represents a tradable instrument."""
    symbol: str
    exchange: str
    instrument_type: str
    last_traded_price: float
    
    @classmethod
    def from_dict(cls, data: dict) -> "Instrument":
        return cls(
            symbol=data["symbol"],
            exchange=data["exchange"],
            instrument_type=data.get("instrument_type", data.get("instrumentType", "")),
            last_traded_price=data.get("last_traded_price", data.get("lastTradedPrice", 0))
        )


@dataclass
class Order:
    """Represents an order."""
    order_id: str
    symbol: str
    exchange: str
    order_type: OrderType
    order_style: OrderStyle
    quantity: int
    price: Optional[float]
    status: OrderStatus
    executed_price: Optional[float]
    created_at: datetime
    updated_at: datetime
    
    @classmethod
    def from_dict(cls, data: dict) -> "Order":
        return cls(
            order_id=data.get("order_id", data.get("orderId", "")),
            symbol=data["symbol"],
            exchange=data["exchange"],
            order_type=OrderType(data.get("order_type", data.get("orderType", ""))),
            order_style=OrderStyle(data.get("order_style", data.get("orderStyle", ""))),
            quantity=data["quantity"],
            price=data.get("price"),
            status=OrderStatus(data["status"]),
            executed_price=data.get("executed_price", data.get("executedPrice")),
            created_at=datetime.fromisoformat(data.get("created_at", data.get("createdAt", "")).replace("Z", "+00:00")) if data.get("created_at") or data.get("createdAt") else datetime.now(),
            updated_at=datetime.fromisoformat(data.get("updated_at", data.get("updatedAt", "")).replace("Z", "+00:00")) if data.get("updated_at") or data.get("updatedAt") else datetime.now()
        )


@dataclass
class Trade:
    """Represents an executed trade."""
    trade_id: str
    order_id: str
    symbol: str
    side: OrderType
    quantity: int
    executed_price: float
    executed_at: datetime
    
    @classmethod
    def from_dict(cls, data: dict) -> "Trade":
        return cls(
            trade_id=data.get("trade_id", data.get("tradeId", "")),
            order_id=data.get("order_id", data.get("orderId", "")),
            symbol=data["symbol"],
            side=OrderType(data["side"]),
            quantity=data["quantity"],
            executed_price=data.get("executed_price", data.get("executedPrice", 0)),
            executed_at=datetime.fromisoformat(data.get("executed_at", data.get("executedAt", "")).replace("Z", "+00:00")) if data.get("executed_at") or data.get("executedAt") else datetime.now()
        )


@dataclass
class Holding:
    """Represents a portfolio holding."""
    symbol: str
    quantity: int
    average_price: float
    current_value: float
    
    @classmethod
    def from_dict(cls, data: dict) -> "Holding":
        return cls(
            symbol=data["symbol"],
            quantity=data["quantity"],
            average_price=data.get("average_price", data.get("averagePrice", 0)),
            current_value=data.get("current_value", data.get("currentValue", 0))
        )


@dataclass
class PlaceOrderRequest:
    """Request to place a new order."""
    symbol: str
    exchange: str
    order_type: OrderType
    order_style: OrderStyle
    quantity: int
    price: Optional[float] = None
    
    def to_dict(self) -> dict:
        data = {
            "symbol": self.symbol,
            "exchange": self.exchange,
            "order_type": self.order_type.value,
            "order_style": self.order_style.value,
            "quantity": self.quantity
        }
        if self.price is not None:
            data["price"] = self.price
        return data


@dataclass 
class OrderResponse:
    """Response from placing an order."""
    order_id: str
    status: OrderStatus
    message: str
    
    @classmethod
    def from_dict(cls, data: dict) -> "OrderResponse":
        return cls(
            order_id=data.get("order_id", data.get("orderId", "")),
            status=OrderStatus(data["status"]),
            message=data["message"]
        )
