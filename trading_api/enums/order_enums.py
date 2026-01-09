"""
Order-related enumerations for the Trading API.
"""
from enum import Enum


class OrderType(str, Enum):
    """Type of order - BUY or SELL"""
    BUY = "BUY"
    SELL = "SELL"


class OrderStyle(str, Enum):
    """Style of order - MARKET or LIMIT"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"


class OrderStatus(str, Enum):
    """Status of an order in its lifecycle"""
    NEW = "NEW"
    PLACED = "PLACED"
    EXECUTED = "EXECUTED"
    CANCELLED = "CANCELLED"
