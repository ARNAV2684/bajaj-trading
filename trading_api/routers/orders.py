"""
Router for Order endpoints.
"""
import logging
from typing import List

from fastapi import APIRouter, Depends, status

from trading_api.models.order import Order, PlaceOrderRequest, OrderResponse
from trading_api.services.order_service import OrderService
from trading_api.dependencies import get_order_service

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/orders",
    tags=["Orders"]
)


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Place a new order",
    description="Place a new BUY or SELL order (MARKET or LIMIT)."
)
async def place_order(
    request: PlaceOrderRequest,
    service: OrderService = Depends(get_order_service)
) -> OrderResponse:
    """
    Place a new order.
    
    - MARKET orders execute immediately at current LTP
    - LIMIT BUY executes if limit price >= LTP
    - LIMIT SELL executes if limit price <= LTP
    - SELL requires sufficient holdings
    
    Returns:
        Order response with order ID, status, and message.
    """
    logger.info(f"POST /api/v1/orders - {request.symbol} {request.order_type} {request.quantity}")
    order, message = service.place_order(request)
    return OrderResponse(
        order_id=order.order_id,
        status=order.status,
        message=message
    )


@router.get(
    "/{order_id}",
    response_model=Order,
    summary="Get order by ID",
    description="Returns the details of a specific order."
)
async def get_order(
    order_id: str,
    service: OrderService = Depends(get_order_service)
) -> Order:
    """
    Get order details by order ID.
    
    Returns:
        Full order details including status.
    
    Raises:
        404: If order not found.
    """
    logger.info(f"GET /api/v1/orders/{order_id}")
    return service.get_order(order_id)


@router.get(
    "",
    response_model=List[Order],
    summary="Get all orders",
    description="Returns a list of all orders."
)
async def get_all_orders(
    service: OrderService = Depends(get_order_service)
) -> List[Order]:
    """
    Get all orders for the user.
    
    Returns:
        List of all orders.
    """
    logger.info("GET /api/v1/orders")
    return service.get_all_orders()


@router.post(
    "/{order_id}/cancel",
    response_model=Order,
    summary="Cancel an order",
    description="Cancel an order if it's in NEW or PLACED status."
)
async def cancel_order(
    order_id: str,
    service: OrderService = Depends(get_order_service)
) -> Order:
    """
    Cancel an order.
    
    Only orders with status NEW or PLACED can be cancelled.
    
    Returns:
        Updated order with CANCELLED status.
    
    Raises:
        404: If order not found.
        409: If order cannot be cancelled (already executed or cancelled).
    """
    logger.info(f"POST /api/v1/orders/{order_id}/cancel")
    return service.cancel_order(order_id)
