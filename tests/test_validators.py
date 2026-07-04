"""
Unit tests for bot/validators.py.

Run with: pytest tests/
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from bot.validators import ValidationError, validate_order


def test_valid_market_order():
    order = validate_order("btcusdt", "buy", "market", "0.01")
    assert order.symbol == "BTCUSDT"
    assert order.side == "BUY"
    assert order.order_type == "MARKET"
    assert order.quantity == 0.01
    assert order.price is None


def test_valid_limit_order():
    order = validate_order("BTCUSDT", "SELL", "LIMIT", "0.01", "60000")
    assert order.order_type == "LIMIT"
    assert order.price == 60000.0


def test_limit_order_missing_price_raises():
    with pytest.raises(ValidationError):
        validate_order("BTCUSDT", "BUY", "LIMIT", "0.01")


def test_market_order_with_price_raises():
    with pytest.raises(ValidationError):
        validate_order("BTCUSDT", "BUY", "MARKET", "0.01", "60000")


def test_invalid_side_raises():
    with pytest.raises(ValidationError):
        validate_order("BTCUSDT", "HOLD", "MARKET", "0.01")


def test_invalid_symbol_raises():
    with pytest.raises(ValidationError):
        validate_order("BTC", "BUY", "MARKET", "0.01")


def test_negative_quantity_raises():
    with pytest.raises(ValidationError):
        validate_order("BTCUSDT", "BUY", "MARKET", "-1")


def test_non_numeric_quantity_raises():
    with pytest.raises(ValidationError):
        validate_order("BTCUSDT", "BUY", "MARKET", "abc")
