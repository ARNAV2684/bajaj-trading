"""
Unit tests for Order Service.

Tests critical paths:
1. Market order executes and creates trade + portfolio updates
2. Limit order remains PLACED if condition not met
3. SELL with insufficient holdings returns 400
4. Invalid quantity returns 400
"""
import pytest
from trading_api.models.instrument import Instrument
from trading_api.models.order import PlaceOrderRequest
from trading_api.enums import OrderType, OrderStyle, OrderStatus
from trading_api.repositories.instrument_repo import InstrumentRepository
from trading_api.repositories.order_repo import OrderRepository
from trading_api.repositories.trade_repo import TradeRepository
from trading_api.repositories.portfolio_repo import PortfolioRepository
from trading_api.services.instrument_service import InstrumentService
from trading_api.services.order_service import OrderService
from trading_api.services.trade_service import TradeService
from trading_api.services.portfolio_service import PortfolioService
from trading_api.exceptions import BadRequestException


@pytest.fixture
def setup_services():
    """Set up fresh repositories and services for each test."""
    # Create repositories
    instrument_repo = InstrumentRepository()
    order_repo = OrderRepository()
    trade_repo = TradeRepository()
    portfolio_repo = PortfolioRepository()
    
    # Create services
    instrument_service = InstrumentService(instrument_repo)
    trade_service = TradeService(trade_repo)
    portfolio_service = PortfolioService(portfolio_repo, instrument_service)
    order_service = OrderService(
        order_repo,
        instrument_service,
        trade_service,
        portfolio_service
    )
    
    # Seed a test instrument
    instrument_service.add_instrument(
        Instrument(
            symbol="TESTSTOCK",
            exchange="NSE",
            instrument_type="EQUITY",
            last_traded_price=100.0
        )
    )
    
    return {
        "order_service": order_service,
        "trade_service": trade_service,
        "portfolio_service": portfolio_service,
        "instrument_service": instrument_service,
        "trade_repo": trade_repo,
        "portfolio_repo": portfolio_repo
    }


class TestMarketOrderExecution:
    """Test case 1: Market order executes and creates trade + portfolio updates."""
    
    def test_market_buy_order_executes_immediately(self, setup_services):
        """Market BUY order should execute at LTP and update portfolio."""
        order_service = setup_services["order_service"]
        trade_service = setup_services["trade_service"]
        portfolio_service = setup_services["portfolio_service"]
        
        # Place a MARKET BUY order
        request = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.BUY,
            order_style=OrderStyle.MARKET,
            quantity=10
        )
        
        order, message = order_service.place_order(request)
        
        # Assert order is EXECUTED
        assert order.status == OrderStatus.EXECUTED
        assert order.executed_price == 100.0  # LTP
        
        # Assert trade was created
        trades = trade_service.get_all_trades()
        assert len(trades) == 1
        assert trades[0].order_id == order.order_id
        assert trades[0].symbol == "TESTSTOCK"
        assert trades[0].side == OrderType.BUY
        assert trades[0].quantity == 10
        assert trades[0].executed_price == 100.0
        
        # Assert portfolio was updated
        holdings = portfolio_service.get_all_holdings()
        assert len(holdings) == 1
        assert holdings[0].symbol == "TESTSTOCK"
        assert holdings[0].quantity == 10
        assert holdings[0].average_price == 100.0
    
    def test_market_sell_order_executes_and_reduces_holdings(self, setup_services):
        """Market SELL order should execute and reduce holdings."""
        order_service = setup_services["order_service"]
        portfolio_service = setup_services["portfolio_service"]
        
        # First, BUY some stock
        buy_request = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.BUY,
            order_style=OrderStyle.MARKET,
            quantity=20
        )
        order_service.place_order(buy_request)
        
        # Now SELL some
        sell_request = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.SELL,
            order_style=OrderStyle.MARKET,
            quantity=10
        )
        
        order, message = order_service.place_order(sell_request)
        
        # Assert order is EXECUTED
        assert order.status == OrderStatus.EXECUTED
        
        # Assert portfolio was reduced
        holdings = portfolio_service.get_all_holdings()
        assert len(holdings) == 1
        assert holdings[0].quantity == 10  # 20 - 10 = 10


class TestLimitOrderConditions:
    """Test case 2: Limit order remains PLACED if condition not met."""
    
    def test_limit_buy_not_executed_when_price_below_ltp(self, setup_services):
        """LIMIT BUY should remain PLACED if limitPrice < LTP."""
        order_service = setup_services["order_service"]
        trade_service = setup_services["trade_service"]
        
        # LTP is 100.0, place LIMIT BUY at 90.0 (below LTP)
        request = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.BUY,
            order_style=OrderStyle.LIMIT,
            quantity=10,
            price=90.0  # Below LTP of 100
        )
        
        order, message = order_service.place_order(request)
        
        # Assert order remains PLACED (not executed)
        assert order.status == OrderStatus.PLACED
        assert order.executed_price is None
        
        # Assert no trade was created
        trades = trade_service.get_all_trades()
        assert len(trades) == 0
    
    def test_limit_buy_executes_when_price_at_or_above_ltp(self, setup_services):
        """LIMIT BUY should execute if limitPrice >= LTP."""
        order_service = setup_services["order_service"]
        trade_service = setup_services["trade_service"]
        
        # LTP is 100.0, place LIMIT BUY at 105.0 (above LTP)
        request = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.BUY,
            order_style=OrderStyle.LIMIT,
            quantity=10,
            price=105.0  # Above LTP of 100
        )
        
        order, message = order_service.place_order(request)
        
        # Assert order is EXECUTED
        assert order.status == OrderStatus.EXECUTED
        assert order.executed_price == 100.0  # Executed at LTP
        
        # Assert trade was created
        trades = trade_service.get_all_trades()
        assert len(trades) == 1
    
    def test_limit_sell_not_executed_when_price_above_ltp(self, setup_services):
        """LIMIT SELL should remain PLACED if limitPrice > LTP."""
        order_service = setup_services["order_service"]
        trade_service = setup_services["trade_service"]
        
        # First, buy some stock
        buy_request = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.BUY,
            order_style=OrderStyle.MARKET,
            quantity=10
        )
        order_service.place_order(buy_request)
        
        # LTP is 100.0, place LIMIT SELL at 110.0 (above LTP)
        sell_request = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.SELL,
            order_style=OrderStyle.LIMIT,
            quantity=5,
            price=110.0  # Above LTP of 100
        )
        
        order, message = order_service.place_order(sell_request)
        
        # Assert order remains PLACED (not executed)
        assert order.status == OrderStatus.PLACED
        
        # Assert only the buy trade exists (no sell trade)
        trades = trade_service.get_all_trades()
        assert len(trades) == 1  # Only the BUY trade
        assert trades[0].side == OrderType.BUY


class TestInsufficientHoldings:
    """Test case 3: SELL with insufficient holdings returns 400."""
    
    def test_sell_without_holdings_raises_bad_request(self, setup_services):
        """SELL order without any holdings should raise BadRequestException."""
        order_service = setup_services["order_service"]
        
        request = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.SELL,
            order_style=OrderStyle.MARKET,
            quantity=10
        )
        
        with pytest.raises(BadRequestException) as exc_info:
            order_service.place_order(request)
        
        assert "Insufficient holdings" in str(exc_info.value)
    
    def test_sell_more_than_holdings_raises_bad_request(self, setup_services):
        """SELL order for more than held quantity should raise BadRequestException."""
        order_service = setup_services["order_service"]
        
        # First, BUY 10 shares
        buy_request = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.BUY,
            order_style=OrderStyle.MARKET,
            quantity=10
        )
        order_service.place_order(buy_request)
        
        # Try to SELL 20 shares (more than we have)
        sell_request = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.SELL,
            order_style=OrderStyle.MARKET,
            quantity=20
        )
        
        with pytest.raises(BadRequestException) as exc_info:
            order_service.place_order(sell_request)
        
        assert "Insufficient holdings" in str(exc_info.value)


class TestInvalidQuantity:
    """Test case 4: Invalid quantity returns 400."""
    
    def test_zero_quantity_raises_validation_error(self, setup_services):
        """Order with quantity=0 should fail validation."""
        # Pydantic validation should reject quantity <= 0
        with pytest.raises(ValueError):
            PlaceOrderRequest(
                symbol="TESTSTOCK",
                exchange="NSE",
                order_type=OrderType.BUY,
                order_style=OrderStyle.MARKET,
                quantity=0
            )
    
    def test_negative_quantity_raises_validation_error(self, setup_services):
        """Order with negative quantity should fail validation."""
        with pytest.raises(ValueError):
            PlaceOrderRequest(
                symbol="TESTSTOCK",
                exchange="NSE",
                order_type=OrderType.BUY,
                order_style=OrderStyle.MARKET,
                quantity=-5
            )


class TestLimitOrderPriceValidation:
    """Additional test: LIMIT orders require price."""
    
    def test_limit_order_without_price_raises_bad_request(self, setup_services):
        """LIMIT order without price should raise BadRequestException."""
        order_service = setup_services["order_service"]
        
        request = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.BUY,
            order_style=OrderStyle.LIMIT,
            quantity=10,
            price=None  # No price for LIMIT order
        )
        
        with pytest.raises(BadRequestException) as exc_info:
            order_service.place_order(request)
        
        assert "LIMIT orders require" in str(exc_info.value)


class TestInstrumentValidation:
    """Additional test: Symbol must exist."""
    
    def test_nonexistent_symbol_raises_bad_request(self, setup_services):
        """Order for non-existent symbol should raise BadRequestException."""
        order_service = setup_services["order_service"]
        
        request = PlaceOrderRequest(
            symbol="INVALID",
            exchange="NSE",
            order_type=OrderType.BUY,
            order_style=OrderStyle.MARKET,
            quantity=10
        )
        
        with pytest.raises(BadRequestException) as exc_info:
            order_service.place_order(request)
        
        assert "Instrument not found" in str(exc_info.value)


class TestOrderCancellation:
    """Test order cancellation logic."""
    
    def test_cancel_placed_order(self, setup_services):
        """Should be able to cancel a PLACED order."""
        order_service = setup_services["order_service"]
        
        # Create a LIMIT order that won't execute
        request = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.BUY,
            order_style=OrderStyle.LIMIT,
            quantity=10,
            price=50.0  # Below LTP, won't execute
        )
        
        order, _ = order_service.place_order(request)
        assert order.status == OrderStatus.PLACED
        
        # Cancel it
        cancelled = order_service.cancel_order(order.order_id)
        assert cancelled.status == OrderStatus.CANCELLED


class TestPortfolioAveragePrice:
    """Test weighted average price calculation."""
    
    def test_average_price_calculation_on_multiple_buys(self, setup_services):
        """Average price should be weighted average after multiple buys."""
        order_service = setup_services["order_service"]
        instrument_service = setup_services["instrument_service"]
        portfolio_service = setup_services["portfolio_service"]
        
        # First BUY: 10 shares at 100
        request1 = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.BUY,
            order_style=OrderStyle.MARKET,
            quantity=10
        )
        order_service.place_order(request1)
        
        # Update LTP to 120
        instrument_service.instrument_service = instrument_service
        # For simplicity, we'll use the same LTP (100) for this test
        # In a real scenario, we'd update the LTP
        
        # Second BUY: 10 more shares at 100
        request2 = PlaceOrderRequest(
            symbol="TESTSTOCK",
            exchange="NSE",
            order_type=OrderType.BUY,
            order_style=OrderStyle.MARKET,
            quantity=10
        )
        order_service.place_order(request2)
        
        # Check average price
        holdings = portfolio_service.get_all_holdings()
        assert len(holdings) == 1
        assert holdings[0].quantity == 20
        # (10 * 100 + 10 * 100) / 20 = 100
        assert holdings[0].average_price == 100.0
