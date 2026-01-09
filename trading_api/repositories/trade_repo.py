"""
In-memory repository for Trade data.
"""
import logging
from datetime import datetime

from trading_api.models.trade import Trade
from trading_api.enums import OrderType

logger = logging.getLogger(__name__)


class TradeRepository:
    """
    In-memory storage for trades using a dictionary.
    Key: trade_id (string)
    Value: Trade object
    """
    
    def __init__(self):
        self._trades: dict[str, Trade] = {}
        self._trade_counter: int = 0
        logger.info("TradeRepository initialized")
    
    def _generate_trade_id(self) -> str:
        """Generate a unique trade ID."""
        self._trade_counter += 1
        return f"TRD-{self._trade_counter:06d}"
    
    def create(self, order_id: str, symbol: str, side: OrderType, 
               quantity: int, executed_price: float) -> Trade:
        """Create a new trade record."""
        trade_id = self._generate_trade_id()
        
        trade = Trade(
            trade_id=trade_id,
            order_id=order_id,
            symbol=symbol,
            side=side,
            quantity=quantity,
            executed_price=executed_price,
            executed_at=datetime.now()
        )
        
        self._trades[trade_id] = trade
        logger.info(f"Created trade: {trade_id} for order {order_id}")
        return trade
    
    def get_by_id(self, trade_id: str) -> Trade | None:
        """Get a trade by its ID."""
        return self._trades.get(trade_id)
    
    def get_by_order_id(self, order_id: str) -> Trade | None:
        """Get a trade by the associated order ID."""
        for trade in self._trades.values():
            if trade.order_id == order_id:
                return trade
        return None
    
    def get_all(self) -> list[Trade]:
        """Get all trades."""
        return list(self._trades.values())
    
    def clear(self) -> None:
        """Clear all trades (useful for testing)."""
        self._trades.clear()
        self._trade_counter = 0
        logger.info("Cleared all trades")
    
    def count(self) -> int:
        """Get the count of trades."""
        return len(self._trades)
