"""
In-memory repository for Order data.
"""
import logging
from typing import Optional
from datetime import datetime
import uuid

from trading_api.models.order import Order, PlaceOrderRequest
from trading_api.enums import OrderStatus

logger = logging.getLogger(__name__)


class OrderRepository:
    """
    In-memory storage for orders using a dictionary.
    Key: order_id (string)
    Value: Order object
    """
    
    def __init__(self):
        self._orders: dict[str, Order] = {}
        self._order_counter: int = 0
        logger.info("OrderRepository initialized")
    
    def _generate_order_id(self) -> str:
        """Generate a unique order ID."""
        self._order_counter += 1
        return f"ORD-{self._order_counter:06d}"
    
    def create(self, request: PlaceOrderRequest) -> Order:
        """Create a new order from a request."""
        now = datetime.now()
        order_id = self._generate_order_id()
        
        order = Order(
            order_id=order_id,
            symbol=request.symbol,
            exchange=request.exchange,
            order_type=request.order_type,
            order_style=request.order_style,
            quantity=request.quantity,
            price=request.price,
            status=OrderStatus.NEW,
            executed_price=None,
            created_at=now,
            updated_at=now
        )
        
        self._orders[order_id] = order
        logger.info(f"Created order: {order_id}")
        return order
    
    def get_by_id(self, order_id: str) -> Optional[Order]:
        """Get an order by its ID."""
        return self._orders.get(order_id)
    
    def get_all(self) -> list[Order]:
        """Get all orders."""
        return list(self._orders.values())
    
    def update_status(self, order_id: str, status: OrderStatus, 
                     executed_price: Optional[float] = None) -> Optional[Order]:
        """Update the status of an order."""
        if order_id in self._orders:
            old_order = self._orders[order_id]
            updated_order = Order(
                order_id=old_order.order_id,
                symbol=old_order.symbol,
                exchange=old_order.exchange,
                order_type=old_order.order_type,
                order_style=old_order.order_style,
                quantity=old_order.quantity,
                price=old_order.price,
                status=status,
                executed_price=executed_price if executed_price else old_order.executed_price,
                created_at=old_order.created_at,
                updated_at=datetime.now()
            )
            self._orders[order_id] = updated_order
            logger.info(f"Updated order {order_id} status to {status}")
            return updated_order
        return None
    
    def clear(self) -> None:
        """Clear all orders (useful for testing)."""
        self._orders.clear()
        self._order_counter = 0
        logger.info("Cleared all orders")
    
    def count(self) -> int:
        """Get the count of orders."""
        return len(self._orders)
