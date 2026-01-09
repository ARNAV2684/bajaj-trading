"""
Bajaj Broking Trading API - Main Application Entry Point

A simulated trading API backend for Bajaj Broking.
Provides REST APIs for instruments, orders, trades, and portfolio management.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from trading_api.config import settings
from trading_api.exceptions.handlers import register_exception_handlers
from trading_api.routers import (
    instruments_router,
    orders_router,
    trades_router,
    portfolio_router
)
from trading_api.dependencies import get_instrument_service
from trading_api.seed_data import seed_instruments

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan handler.
    Seeds data on startup.
    """
    # Startup
    logger.info("Starting Bajaj Broking Trading API...")
    
    # Seed instruments
    instrument_service = get_instrument_service()
    count = seed_instruments(instrument_service)
    logger.info(f"Application started. Seeded {count} instruments.")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Bajaj Broking Trading API...")


# Create FastAPI application
app = FastAPI(
    title=settings.api_title,
    description=settings.api_description,
    version=settings.api_version,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register exception handlers
register_exception_handlers(app)

# Include routers
app.include_router(instruments_router)
app.include_router(orders_router)
app.include_router(trades_router)
app.include_router(portfolio_router)


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - API health check."""
    return {
        "message": "Welcome to Bajaj Broking Trading API",
        "version": settings.api_version,
        "docs": "/docs",
        "status": "healthy"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "trading_api.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
