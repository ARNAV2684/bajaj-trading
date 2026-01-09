"""
Bajaj Broking Trading SDK

A Python client library for interacting with the Bajaj Broking Trading API.

Usage:
    from trading_sdk import TradingClient, PlaceOrderRequest
    from trading_sdk.models import OrderType, OrderStyle

    client = TradingClient("http://localhost:8000")
    instruments = client.get_instruments()

Author: Bajaj Broking
Version: 1.0.0
"""

from .client import TradingClient, create_client
from .models import (
    Instrument,
    Order,
    Trade,
    Holding,
    PlaceOrderRequest,
    OrderResponse,
    OrderType,
    OrderStyle,
    OrderStatus,
)
from .exceptions import (
    TradingApiException,
    BadRequestException,
    NotFoundException,
    ConflictException,
    ServerException,
)

__version__ = "1.0.0"
__author__ = "Bajaj Broking"

__all__ = [
    # Client
    "TradingClient",
    "create_client",
    # Models
    "Instrument",
    "Order",
    "Trade",
    "Holding",
    "PlaceOrderRequest",
    "OrderResponse",
    # Enums
    "OrderType",
    "OrderStyle",
    "OrderStatus",
    # Exceptions
    "TradingApiException",
    "BadRequestException",
    "NotFoundException",
    "ConflictException",
    "ServerException",
]
