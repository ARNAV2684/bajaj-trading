"""
Trading API Client SDK.

A Python client library for interacting with the Bajaj Broking Trading API.
Provides type-safe methods for all trading operations.

Example:
    from trading_sdk import TradingClient, PlaceOrderRequest
    from trading_sdk.models import OrderType, OrderStyle

    with TradingClient("http://localhost:8000") as client:
        instruments = client.get_instruments()
        order = client.place_order(PlaceOrderRequest(...))
"""

import httpx
from typing import List, Optional

from .models import (
    Instrument,
    Order,
    Trade,
    Holding,
    PlaceOrderRequest,
    OrderResponse,
)
from .exceptions import (
    TradingApiException,
    BadRequestException,
    NotFoundException,
    ConflictException,
    ServerException,
)


class TradingClient:
    """
    Client for the Bajaj Broking Trading API.
    
    Usage:
        client = TradingClient("http://localhost:8000")
        
        # Get all instruments
        instruments = client.get_instruments()
        
        # Place an order
        from trading_sdk import PlaceOrderRequest, OrderType, OrderStyle
        request = PlaceOrderRequest(
            symbol="RELIANCE",
            exchange="NSE",
            order_type=OrderType.BUY,
            order_style=OrderStyle.MARKET,
            quantity=10
        )
        order = client.place_order(request)
        
        # Get portfolio
        holdings = client.get_portfolio()
    """
    
    def __init__(self, base_url: str, token: Optional[str] = None, 
                 timeout: float = 30.0):
        """
        Initialize the Trading Client.
        
        Args:
            base_url: Base URL of the Trading API (e.g., "http://localhost:8000")
            token: Optional authentication token (not used in simulation)
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        
        # Build headers
        self.headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        if token:
            self.headers["Authorization"] = f"Bearer {token}"
        
        # Create HTTP client
        self._client = httpx.Client(
            base_url=self.base_url,
            headers=self.headers,
            timeout=timeout
        )
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
    
    def close(self):
        """Close the HTTP client."""
        self._client.close()
    
    def _handle_response(self, response: httpx.Response) -> dict:
        """
        Handle API response and raise appropriate exceptions for errors.
        """
        if response.status_code >= 200 and response.status_code < 300:
            if response.content:
                return response.json()
            return {}
        
        # Parse error response
        try:
            error_data = response.json()
            message = error_data.get("message", "Unknown error")
        except Exception:
            message = response.text or "Unknown error"
        
        # Raise appropriate exception based on status code
        if response.status_code == 400:
            raise BadRequestException(message)
        elif response.status_code == 404:
            raise NotFoundException(message)
        elif response.status_code == 409:
            raise ConflictException(message)
        elif response.status_code >= 500:
            raise ServerException(message, response.status_code)
        else:
            raise TradingApiException(message, response.status_code, "API Error")
    
    # ==================== Instruments ====================
    
    def get_instruments(self) -> List[Instrument]:
        """
        Get all available tradable instruments.
        
        Returns:
            List of Instrument objects.
        
        Example:
            instruments = client.get_instruments()
            for inst in instruments:
                print(f"{inst.symbol}: {inst.last_traded_price}")
        """
        response = self._client.get("/api/v1/instruments")
        data = self._handle_response(response)
        return [Instrument.from_dict(item) for item in data]
    
    # ==================== Orders ====================
    
    def place_order(self, request: PlaceOrderRequest) -> Order:
        """
        Place a new order.
        
        Args:
            request: PlaceOrderRequest with order details.
        
        Returns:
            Order object with order details and status.
        
        Raises:
            BadRequestException: If validation fails (invalid quantity, 
                                 missing price for LIMIT, insufficient holdings)
        
        Example:
            request = PlaceOrderRequest(
                symbol="RELIANCE",
                exchange="NSE",
                order_type=OrderType.BUY,
                order_style=OrderStyle.MARKET,
                quantity=10
            )
            order = client.place_order(request)
            print(f"Order {order.order_id} status: {order.status}")
        """
        response = self._client.post("/api/v1/orders", json=request.to_dict())
        # The response is OrderResponse, but we'll fetch the full order
        response_data = self._handle_response(response)
        order_response = OrderResponse.from_dict(response_data)
        
        # Fetch full order details
        return self.get_order(order_response.order_id)
    
    def get_order(self, order_id: str) -> Order:
        """
        Get order details by order ID.
        
        Args:
            order_id: The order ID to look up.
        
        Returns:
            Order object with full order details.
        
        Raises:
            NotFoundException: If order doesn't exist.
        
        Example:
            order = client.get_order("ORD-000001")
            print(f"Status: {order.status}")
        """
        response = self._client.get(f"/api/v1/orders/{order_id}")
        data = self._handle_response(response)
        return Order.from_dict(data)
    
    def get_orders(self) -> List[Order]:
        """
        Get all orders.
        
        Returns:
            List of all Order objects.
        
        Example:
            orders = client.get_orders()
            for order in orders:
                print(f"{order.order_id}: {order.status}")
        """
        response = self._client.get("/api/v1/orders")
        data = self._handle_response(response)
        return [Order.from_dict(item) for item in data]
    
    def cancel_order(self, order_id: str) -> Order:
        """
        Cancel an order.
        
        Only orders with status NEW or PLACED can be cancelled.
        
        Args:
            order_id: The order ID to cancel.
        
        Returns:
            Order object with updated CANCELLED status.
        
        Raises:
            NotFoundException: If order doesn't exist.
            ConflictException: If order cannot be cancelled.
        
        Example:
            cancelled_order = client.cancel_order("ORD-000001")
            print(f"Order cancelled: {cancelled_order.status}")
        """
        response = self._client.post(f"/api/v1/orders/{order_id}/cancel")
        data = self._handle_response(response)
        return Order.from_dict(data)
    
    # ==================== Trades ====================
    
    def get_trades(self) -> List[Trade]:
        """
        Get all executed trades.
        
        Returns:
            List of Trade objects.
        
        Example:
            trades = client.get_trades()
            for trade in trades:
                print(f"{trade.trade_id}: {trade.symbol} {trade.side} @ {trade.executed_price}")
        """
        response = self._client.get("/api/v1/trades")
        data = self._handle_response(response)
        return [Trade.from_dict(item) for item in data]
    
    # ==================== Portfolio ====================
    
    def get_portfolio(self) -> List[Holding]:
        """
        Get all portfolio holdings.
        
        Returns:
            List of Holding objects.
        
        Example:
            holdings = client.get_portfolio()
            for holding in holdings:
                print(f"{holding.symbol}: {holding.quantity} @ avg {holding.average_price}")
        """
        response = self._client.get("/api/v1/portfolio")
        data = self._handle_response(response)
        return [Holding.from_dict(item) for item in data]


# Convenience function for creating client
def create_client(base_url: str = "http://localhost:8000", 
                  token: Optional[str] = None) -> TradingClient:
    """
    Create a TradingClient instance.
    
    Args:
        base_url: Base URL of the Trading API.
        token: Optional authentication token.
    
    Returns:
        TradingClient instance.
    
    Example:
        from trading_sdk import create_client
        client = create_client("http://localhost:8000")
    """
    return TradingClient(base_url, token)
