"""
Unit tests for bot/orders.py.

Run with: pytest tests/
"""

import sys
import os
from unittest.mock import MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from bot.client import BinanceClientError, FuturesTestnetClient
from bot.orders import place_order, OrderResult
from bot.validators import OrderRequest


def test_place_order_success():
    # Arrange
    mock_client = MagicMock(spec=FuturesTestnetClient)
    mock_client.place_order.return_value = {
        "orderId": 123456789,
        "status": "FILLED",
        "executedQty": "0.010",
        "avgPrice": "60123.40",
    }
    
    order_request = OrderRequest(
        symbol="BTCUSDT",
        side="BUY",
        order_type="MARKET",
        quantity=0.01,
        price=None
    )

    # Act
    result = place_order(mock_client, order_request)

    # Assert
    assert result.success is True
    assert result.order_id == 123456789
    assert result.status == "FILLED"
    assert result.executed_qty == "0.010"
    assert result.avg_price == "60123.40"
    assert result.error_message is None
    mock_client.place_order.assert_called_once_with(
        symbol="BTCUSDT",
        side="BUY",
        order_type="MARKET",
        quantity=0.01,
        price=None
    )


def test_place_order_failure():
    # Arrange
    mock_client = MagicMock(spec=FuturesTestnetClient)
    mock_client.place_order.side_effect = BinanceClientError("Binance API error: APIError(code=-2015): Invalid API-key")
    
    order_request = OrderRequest(
        symbol="BTCUSDT",
        side="BUY",
        order_type="MARKET",
        quantity=0.01,
        price=None
    )

    # Act
    result = place_order(mock_client, order_request)

    # Assert
    assert result.success is False
    assert result.order_id is None
    assert result.error_message == "Binance API error: APIError(code=-2015): Invalid API-key"
