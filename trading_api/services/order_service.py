"""
Service layer for Order operations.
Contains the core order execution logic.
"""
import logging
from typing import Tuple

from trading_api.models.order import Order, PlaceOrderRequest, OrderResponse
from trading_api.models.trade import Trade
from trading_api.repositories.order_repo import OrderRepository
from trading_api.services.instrument_service import InstrumentService
from trading_api.services.trade_service import TradeService
from trading_api.services.portfolio_service import PortfolioService
from trading_api.enums import OrderType, OrderStyle, OrderStatus
from trading_api.exceptions import BadRequestException, NotFoundException, ConflictException

logger = logging.getLogger(__name__)


class OrderService:
    """
    Business logic for order operations including execution simulation.
    
    Execution Logic:
    ----------------
    MARKET orders: Execute immediately at current LTP
    
    LIMIT orders:
    - BUY: Execute only if limitPrice >= LTP (willing to pay at least LTP)
    - SELL: Execute only if limitPrice <= LTP (willing to accept at most LTP)
    - Otherwise, order remains PLACED (not executed)
    
    On Execution:
    - Create Trade record
    - Update Portfolio:
      - BUY: Add holding, update weighted average price
      - SELL: Reduce holding, remove if quantity becomes 0
    """
    
    def __init__(self, 
                 order_repository: OrderRepository,
                 instrument_service: InstrumentService,
                 trade_service: TradeService,
                 portfolio_service: PortfolioService):
        self.order_repository = order_repository
        self.instrument_service = instrument_service
        self.trade_service = trade_service
        self.portfolio_service = portfolio_service
        logger.info("OrderService initialized")
    
    def place_order(self, request: PlaceOrderRequest) -> Tuple[Order, str]:
        """
        Place a new order with validation and execution.
        
        Returns:
            Tuple of (Order, message string)
        
        Raises:
            BadRequestException: For validation errors
            NotFoundException: If instrument doesn't exist
        """
        # Validate instrument exists on the specified exchange
        if not self.instrument_service.instrument_exists(request.symbol):
            raise BadRequestException(f"Instrument not found: {request.symbol}")
        
        if not self.instrument_service.instrument_exists_on_exchange(request.symbol, request.exchange):
            raise BadRequestException(
                f"Instrument {request.symbol} is not available on {request.exchange}. "
                f"Please check the correct exchange for this symbol."
            )
        
        # Validate LIMIT order has price
        if request.order_style == OrderStyle.LIMIT:
            if request.price is None or request.price <= 0:
                raise BadRequestException("LIMIT orders require a positive price")
        
        # Get current LTP
        ltp = self.instrument_service.get_ltp(request.symbol)
        if ltp is None:
            raise BadRequestException(f"Could not get LTP for {request.symbol}")
        
        # For SELL orders, validate sufficient holdings
        if request.order_type == OrderType.SELL:
            if not self.portfolio_service.has_sufficient_holdings(
                request.symbol, request.quantity
            ):
                raise BadRequestException("Insufficient holdings")
        
        # Create the order
        order = self.order_repository.create(request)
        logger.info(f"Order created: {order.order_id}")
        
        # Update status to PLACED
        order = self.order_repository.update_status(order.order_id, OrderStatus.PLACED)
        
        # Attempt execution
        executed, execution_price, message = self._try_execute_order(order, ltp)
        
        if executed:
            # Update order status to EXECUTED
            order = self.order_repository.update_status(
                order.order_id, OrderStatus.EXECUTED, execution_price
            )
            
            # Create trade record
            self.trade_service.create_trade(
                order_id=order.order_id,
                symbol=order.symbol,
                side=order.order_type,
                quantity=order.quantity,
                executed_price=execution_price
            )
            
            # Update portfolio
            if order.order_type == OrderType.BUY:
                self.portfolio_service.add_holding(
                    symbol=order.symbol,
                    quantity=order.quantity,
                    executed_price=execution_price
                )
            else:  # SELL
                self.portfolio_service.reduce_holding(
                    symbol=order.symbol,
                    quantity=order.quantity
                )
            
            logger.info(f"Order {order.order_id} executed at {execution_price}")
        else:
            logger.info(f"Order {order.order_id} placed but not executed: {message}")
        
        return order, message
    
    def _try_execute_order(self, order: Order, ltp: float) -> Tuple[bool, float, str]:
        """
        Attempt to execute an order based on order style and market conditions.
        
        Returns:
            Tuple of (executed: bool, execution_price: float, message: str)
        """
        if order.order_style == OrderStyle.MARKET:
            # MARKET orders execute immediately at LTP
            return True, ltp, f"Order executed at market price {ltp}"
        
        else:  # LIMIT order
            limit_price = order.price
            
            if order.order_type == OrderType.BUY:
                # BUY LIMIT: Execute if limit price >= LTP
                if limit_price >= ltp:
                    return True, ltp, f"LIMIT BUY executed at {ltp} (limit: {limit_price})"
                else:
                    return False, 0, f"LIMIT BUY not executed: limit {limit_price} < LTP {ltp}"
            
            else:  # SELL LIMIT
                # SELL LIMIT: Execute if limit price <= LTP
                if limit_price <= ltp:
                    return True, ltp, f"LIMIT SELL executed at {ltp} (limit: {limit_price})"
                else:
                    return False, 0, f"LIMIT SELL not executed: limit {limit_price} > LTP {ltp}"
    
    def get_order(self, order_id: str) -> Order:
        """
        Get order by ID.
        
        Raises:
            NotFoundException: If order doesn't exist
        """
        order = self.order_repository.get_by_id(order_id)
        if order is None:
            raise NotFoundException(f"Order not found: {order_id}")
        return order
    
    def get_all_orders(self) -> list[Order]:
        """Get all orders."""
        return self.order_repository.get_all()
    
    def cancel_order(self, order_id: str) -> Order:
        """
        Cancel an order.
        
        Only orders with status NEW or PLACED can be cancelled.
        
        Raises:
            NotFoundException: If order doesn't exist
            ConflictException: If order cannot be cancelled
        """
        order = self.get_order(order_id)
        
        if order.status not in [OrderStatus.NEW, OrderStatus.PLACED]:
            raise ConflictException(
                f"Cannot cancel order with status {order.status.value}. "
                f"Only NEW or PLACED orders can be cancelled."
            )
        
        order = self.order_repository.update_status(order_id, OrderStatus.CANCELLED)
        logger.info(f"Order {order_id} cancelled")
        return order
