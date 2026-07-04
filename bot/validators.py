"""
Input validation for order requests.

Kept separate from the CLI and the API client so validation rules can be
unit-tested in isolation and reused if another interface (e.g. a future
web UI) is added on top of the same bot logic.
"""

import re
from dataclasses import dataclass
from typing import Optional


class ValidationError(Exception):
    """Raised when user-supplied order parameters fail validation."""


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}
SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{5,20}$")


@dataclass
class OrderRequest:
    """A validated, normalized order request ready to send to the API layer."""

    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None


def validate_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
) -> OrderRequest:
    """
    Validate raw CLI input and return a normalized OrderRequest.

    Raises:
        ValidationError: if any field is missing, malformed, or inconsistent
            (e.g. a LIMIT order submitted without a price).
    """
    if not symbol:
        raise ValidationError("Symbol is required.")
    symbol = symbol.strip().upper()
    if not SYMBOL_PATTERN.match(symbol):
        raise ValidationError(
            f"Invalid symbol '{symbol}'. Expected format like 'BTCUSDT'."
        )

    if not side:
        raise ValidationError("Side is required.")
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(f"Invalid side '{side}'. Must be one of {VALID_SIDES}.")

    if not order_type:
        raise ValidationError("Order type is required.")
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}'. Must be one of {VALID_ORDER_TYPES}."
        )

    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Quantity must be a number, got '{quantity}'.")
    if quantity <= 0:
        raise ValidationError("Quantity must be greater than zero.")

    normalized_price = None
    if order_type == "LIMIT":
        if price is None:
            raise ValidationError("Price is required for LIMIT orders.")
        try:
            normalized_price = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"Price must be a number, got '{price}'.")
        if normalized_price <= 0:
            raise ValidationError("Price must be greater than zero.")
    elif price is not None:
        # Price given for a MARKET order is ignored but flagged, not silently dropped
        raise ValidationError("Price must not be supplied for MARKET orders.")

    return OrderRequest(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=normalized_price,
    )
