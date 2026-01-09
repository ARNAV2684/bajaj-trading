"""
Integration tests for the Trading API endpoints.
"""
import pytest
from fastapi.testclient import TestClient

from trading_api.main import app
from trading_api.dependencies import reset_all_data, get_instrument_service
from trading_api.seed_data import seed_instruments


@pytest.fixture
def client():
    """Create a test client and reset data for each test."""
    reset_all_data()
    # Seed instruments
    seed_instruments(get_instrument_service())
    
    with TestClient(app) as test_client:
        yield test_client


class TestInstrumentsEndpoint:
    """Tests for /api/v1/instruments endpoint."""
    
    def test_get_instruments_returns_seeded_data(self, client):
        """GET /api/v1/instruments should return seeded instruments."""
        response = client.get("/api/v1/instruments")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 15  # 15 seeded instruments
        
        # Check structure
        instrument = data[0]
        assert "symbol" in instrument
        assert "exchange" in instrument
        assert "instrument_type" in instrument
        assert "last_traded_price" in instrument


class TestOrdersEndpoint:
    """Tests for /api/v1/orders endpoints."""
    
    def test_place_market_buy_order_success(self, client):
        """POST /api/v1/orders with valid market order should return 201."""
        response = client.post("/api/v1/orders", json={
            "symbol": "RELIANCE",
            "exchange": "NSE",
            "order_type": "BUY",
            "order_style": "MARKET",
            "quantity": 10
        })
        
        assert response.status_code == 201
        data = response.json()
        assert "order_id" in data
        assert data["status"] == "EXECUTED"
    
    def test_place_order_invalid_quantity_returns_400(self, client):
        """POST /api/v1/orders with quantity <= 0 should return 400."""
        response = client.post("/api/v1/orders", json={
            "symbol": "RELIANCE",
            "exchange": "NSE",
            "order_type": "BUY",
            "order_style": "MARKET",
            "quantity": 0
        })
        
        assert response.status_code == 400
    
    def test_place_order_invalid_symbol_returns_400(self, client):
        """POST /api/v1/orders with non-existent symbol should return 400."""
        response = client.post("/api/v1/orders", json={
            "symbol": "INVALID",
            "exchange": "NSE",
            "order_type": "BUY",
            "order_style": "MARKET",
            "quantity": 10
        })
        
        assert response.status_code == 400
        data = response.json()
        assert "Instrument not found" in data["message"]
    
    def test_place_limit_order_without_price_returns_400(self, client):
        """POST /api/v1/orders LIMIT without price should return 400."""
        response = client.post("/api/v1/orders", json={
            "symbol": "RELIANCE",
            "exchange": "NSE",
            "order_type": "BUY",
            "order_style": "LIMIT",
            "quantity": 10
        })
        
        assert response.status_code == 400
    
    def test_get_order_success(self, client):
        """GET /api/v1/orders/{orderId} should return order details."""
        # First create an order
        create_response = client.post("/api/v1/orders", json={
            "symbol": "RELIANCE",
            "exchange": "NSE",
            "order_type": "BUY",
            "order_style": "MARKET",
            "quantity": 10
        })
        order_id = create_response.json()["order_id"]
        
        # Get the order
        response = client.get(f"/api/v1/orders/{order_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["order_id"] == order_id
        assert data["symbol"] == "RELIANCE"
        assert data["status"] == "EXECUTED"
    
    def test_get_order_not_found_returns_404(self, client):
        """GET /api/v1/orders/{orderId} for non-existent order should return 404."""
        response = client.get("/api/v1/orders/INVALID-ID")
        
        assert response.status_code == 404
    
    def test_sell_without_holdings_returns_400(self, client):
        """POST /api/v1/orders SELL without holdings should return 400."""
        response = client.post("/api/v1/orders", json={
            "symbol": "RELIANCE",
            "exchange": "NSE",
            "order_type": "SELL",
            "order_style": "MARKET",
            "quantity": 10
        })
        
        assert response.status_code == 400
        data = response.json()
        assert "Insufficient holdings" in data["message"]


class TestTradesEndpoint:
    """Tests for /api/v1/trades endpoint."""
    
    def test_get_trades_empty_initially(self, client):
        """GET /api/v1/trades should return empty list initially."""
        response = client.get("/api/v1/trades")
        
        assert response.status_code == 200
        data = response.json()
        assert data == []
    
    def test_get_trades_after_order_execution(self, client):
        """GET /api/v1/trades should return trades after order execution."""
        # Execute an order
        client.post("/api/v1/orders", json={
            "symbol": "RELIANCE",
            "exchange": "NSE",
            "order_type": "BUY",
            "order_style": "MARKET",
            "quantity": 10
        })
        
        response = client.get("/api/v1/trades")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["symbol"] == "RELIANCE"
        assert data[0]["side"] == "BUY"
        assert data[0]["quantity"] == 10


class TestPortfolioEndpoint:
    """Tests for /api/v1/portfolio endpoint."""
    
    def test_get_portfolio_empty_initially(self, client):
        """GET /api/v1/portfolio should return empty list initially."""
        response = client.get("/api/v1/portfolio")
        
        assert response.status_code == 200
        data = response.json()
        assert data == []
    
    def test_get_portfolio_after_buy(self, client):
        """GET /api/v1/portfolio should return holdings after buy."""
        # Execute a buy order
        client.post("/api/v1/orders", json={
            "symbol": "RELIANCE",
            "exchange": "NSE",
            "order_type": "BUY",
            "order_style": "MARKET",
            "quantity": 10
        })
        
        response = client.get("/api/v1/portfolio")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["symbol"] == "RELIANCE"
        assert data[0]["quantity"] == 10


class TestOrderCancellation:
    """Tests for order cancellation."""
    
    def test_cancel_placed_order(self, client):
        """POST /api/v1/orders/{orderId}/cancel should cancel placed order."""
        # Create a LIMIT order that won't execute
        create_response = client.post("/api/v1/orders", json={
            "symbol": "RELIANCE",
            "exchange": "NSE",
            "order_type": "BUY",
            "order_style": "LIMIT",
            "quantity": 10,
            "price": 100.0  # Way below LTP
        })
        order_id = create_response.json()["order_id"]
        
        # Cancel it
        response = client.post(f"/api/v1/orders/{order_id}/cancel")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "CANCELLED"
    
    def test_cancel_executed_order_returns_409(self, client):
        """POST /api/v1/orders/{orderId}/cancel for executed order should return 409."""
        # Create a market order that executes immediately
        create_response = client.post("/api/v1/orders", json={
            "symbol": "RELIANCE",
            "exchange": "NSE",
            "order_type": "BUY",
            "order_style": "MARKET",
            "quantity": 10
        })
        order_id = create_response.json()["order_id"]
        
        # Try to cancel it
        response = client.post(f"/api/v1/orders/{order_id}/cancel")
        
        assert response.status_code == 409


class TestHealthEndpoints:
    """Tests for health check endpoints."""
    
    def test_root_endpoint(self, client):
        """GET / should return welcome message."""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "Welcome" in data["message"]
    
    def test_health_endpoint(self, client):
        """GET /health should return healthy status."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
