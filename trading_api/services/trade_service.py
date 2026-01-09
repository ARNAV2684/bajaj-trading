"""
Service layer for Trade operations.
"""
import logging

from trading_api.models.trade import Trade
from trading_api.repositories.trade_repo import TradeRepository
from trading_api.enums import OrderType

logger = logging.getLogger(__name__)


class TradeService:
    """
    Business logic for trade operations.
    """
    
    def __init__(self, repository: TradeRepository):
        self.repository = repository
        logger.info("TradeService initialized")
    
    def get_all_trades(self) -> list[Trade]:
        """Get all trades for the user."""
        trades = self.repository.get_all()
        logger.debug(f"Fetched {len(trades)} trades")
        return trades
    
    def get_trade(self, trade_id: str) -> Trade | None:
        """Get a specific trade by ID."""
        return self.repository.get_by_id(trade_id)
    
    def create_trade(self, order_id: str, symbol: str, side: OrderType,
                     quantity: int, executed_price: float) -> Trade:
        """Create a new trade record."""
        trade = self.repository.create(
            order_id=order_id,
            symbol=symbol,
            side=side,
            quantity=quantity,
            executed_price=executed_price
        )
        logger.info(f"Trade created: {trade.trade_id}")
        return trade
