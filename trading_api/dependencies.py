"""
Dependency Injection Module.

This module provides singleton instances of repositories and services
for the Trading API. FastAPI's dependency injection system uses
these functions to provide dependencies to route handlers.

Pattern:
    - Repositories are created once at module load
    - Services are wired together with their dependencies
    - Getter functions return singleton instances
"""

from trading_api.repositories.instrument_repo import InstrumentRepository
from trading_api.repositories.order_repo import OrderRepository
from trading_api.repositories.trade_repo import TradeRepository
from trading_api.repositories.portfolio_repo import PortfolioRepository
from trading_api.services.instrument_service import InstrumentService
from trading_api.services.order_service import OrderService
from trading_api.services.trade_service import TradeService
from trading_api.services.portfolio_service import PortfolioService


# =============================================================================
# Repository Singletons
# =============================================================================

_instrument_repository = InstrumentRepository()
_order_repository = OrderRepository()
_trade_repository = TradeRepository()
_portfolio_repository = PortfolioRepository()


# =============================================================================
# Service Singletons
# =============================================================================

_instrument_service = InstrumentService(_instrument_repository)
_trade_service = TradeService(_trade_repository)
_portfolio_service = PortfolioService(_portfolio_repository, _instrument_service)
_order_service = OrderService(
    _order_repository,
    _instrument_service,
    _trade_service,
    _portfolio_service,
)


# =============================================================================
# Dependency Injection Functions
# =============================================================================

def get_instrument_repository() -> InstrumentRepository:
    """Get the instrument repository singleton."""
    return _instrument_repository


def get_order_repository() -> OrderRepository:
    """Get the order repository singleton."""
    return _order_repository


def get_trade_repository() -> TradeRepository:
    """Get the trade repository singleton."""
    return _trade_repository


def get_portfolio_repository() -> PortfolioRepository:
    """Get the portfolio repository singleton."""
    return _portfolio_repository


def get_instrument_service() -> InstrumentService:
    """Get the instrument service singleton."""
    return _instrument_service


def get_order_service() -> OrderService:
    """Get the order service singleton."""
    return _order_service


def get_trade_service() -> TradeService:
    """Get the trade service singleton."""
    return _trade_service


def get_portfolio_service() -> PortfolioService:
    """Get the portfolio service singleton."""
    return _portfolio_service


def reset_all_data() -> None:
    """Reset all data (useful for testing)."""
    _instrument_repository.clear()
    _order_repository.clear()
    _trade_repository.clear()
    _portfolio_repository.clear()
