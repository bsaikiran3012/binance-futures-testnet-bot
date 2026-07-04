"""
Order placement logic.

Sits between the CLI and the API client: takes a validated OrderRequest,
logs a human-readable summary before sending it, calls the client, and
normalizes the response into a small result object the CLI can print.
"""

import logging
from dataclasses import dataclass
from typing import Any, Dict, Optional

from bot.client import BinanceClientError, FuturesTestnetClient
from bot.validators import OrderRequest

logger = logging.getLogger("trading_bot.orders")


@dataclass
class OrderResult:
    """Normalized outcome of an order placement attempt, for display in the CLI."""

    success: bool
    order_id: Optional[int] = None
    status: Optional[str] = None
    executed_qty: Optional[str] = None
    avg_price: Optional[str] = None
    raw_response: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None


def place_order(client: FuturesTestnetClient, order: OrderRequest) -> OrderResult:
    """
    Submit a validated order request through the given client.

    Never raises: all failures are captured and returned as a failed
    OrderResult so the CLI can print a clean success/failure message.
    """
    summary = (
        f"{order.side} {order.order_type} {order.quantity} {order.symbol}"
        + (f" @ {order.price}" if order.price else "")
    )
    logger.info("Order request: %s", summary)

    try:
        response = client.place_order(
            symbol=order.symbol,
            side=order.side,
            order_type=order.order_type,
            quantity=order.quantity,
            price=order.price,
        )
    except BinanceClientError as exc:
        logger.error("Order failed: %s", exc)
        return OrderResult(success=False, error_message=str(exc))

    result = OrderResult(
        success=True,
        order_id=response.get("orderId"),
        status=response.get("status"),
        executed_qty=response.get("executedQty"),
        avg_price=response.get("avgPrice"),
        raw_response=response,
    )
    logger.info(
        "Order accepted: orderId=%s status=%s executedQty=%s avgPrice=%s",
        result.order_id,
        result.status,
        result.executed_qty,
        result.avg_price,
    )
    return result
