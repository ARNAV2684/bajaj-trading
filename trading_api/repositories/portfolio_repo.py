"""
In-memory repository for Portfolio/Holdings data.
"""
import logging
from typing import Optional

from trading_api.models.holding import Holding

logger = logging.getLogger(__name__)


class PortfolioRepository:
    """
    In-memory storage for portfolio holdings using a dictionary.
    Key: symbol (string)
    Value: Holding object
    
    This represents a single user's portfolio (mocked user scenario).
    """
    
    def __init__(self):
        self._holdings: dict[str, Holding] = {}
        logger.info("PortfolioRepository initialized")
    
    def get_by_symbol(self, symbol: str) -> Optional[Holding]:
        """Get holding for a specific symbol."""
        return self._holdings.get(symbol)
    
    def get_all(self) -> list[Holding]:
        """Get all holdings."""
        return list(self._holdings.values())
    
    def add_holding(self, symbol: str, quantity: int, price: float, 
                    current_ltp: float) -> Holding:
        """
        Add or update a holding after a BUY order.
        Updates the weighted average price.
        """
        existing = self._holdings.get(symbol)
        
        if existing:
            # Calculate new weighted average price
            total_qty = existing.quantity + quantity
            new_avg_price = (
                (existing.average_price * existing.quantity) + (price * quantity)
            ) / total_qty
            
            holding = Holding(
                symbol=symbol,
                quantity=total_qty,
                average_price=round(new_avg_price, 2),
                current_value=round(total_qty * current_ltp, 2)
            )
        else:
            # New holding
            holding = Holding(
                symbol=symbol,
                quantity=quantity,
                average_price=round(price, 2),
                current_value=round(quantity * current_ltp, 2)
            )
        
        self._holdings[symbol] = holding
        logger.info(f"Updated holding for {symbol}: qty={holding.quantity}, avg={holding.average_price}")
        return holding
    
    def reduce_holding(self, symbol: str, quantity: int, 
                       current_ltp: float) -> Optional[Holding]:
        """
        Reduce holding after a SELL order.
        If quantity becomes 0, remove the holding.
        Returns None if holding doesn't exist or insufficient quantity.
        """
        existing = self._holdings.get(symbol)
        
        if not existing:
            return None
        
        if existing.quantity < quantity:
            return None  # Insufficient holdings
        
        new_qty = existing.quantity - quantity
        
        if new_qty == 0:
            # Remove the holding entirely
            del self._holdings[symbol]
            logger.info(f"Removed holding for {symbol} (qty became 0)")
            return Holding(
                symbol=symbol,
                quantity=0,
                average_price=0,
                current_value=0
            )
        else:
            # Update holding with reduced quantity (average price stays same)
            holding = Holding(
                symbol=symbol,
                quantity=new_qty,
                average_price=existing.average_price,  # Unchanged on sell
                current_value=round(new_qty * current_ltp, 2)
            )
            self._holdings[symbol] = holding
            logger.info(f"Reduced holding for {symbol}: qty={new_qty}")
            return holding
    
    def has_sufficient_quantity(self, symbol: str, quantity: int) -> bool:
        """Check if there's sufficient quantity to sell."""
        holding = self._holdings.get(symbol)
        return holding is not None and holding.quantity >= quantity
    
    def update_current_values(self, get_ltp_func) -> None:
        """
        Update current values for all holdings based on latest LTP.
        get_ltp_func: A function that takes symbol and returns current LTP.
        """
        for symbol in self._holdings:
            holding = self._holdings[symbol]
            ltp = get_ltp_func(symbol)
            if ltp:
                self._holdings[symbol] = Holding(
                    symbol=holding.symbol,
                    quantity=holding.quantity,
                    average_price=holding.average_price,
                    current_value=round(holding.quantity * ltp, 2)
                )
    
    def clear(self) -> None:
        """Clear all holdings (useful for testing)."""
        self._holdings.clear()
        logger.info("Cleared all holdings")
    
    def count(self) -> int:
        """Get the count of holdings."""
        return len(self._holdings)
