"""
Thin wrapper around the Binance Futures Testnet REST API.

Uses `python-binance` for request signing and connection handling, but
keeps all Binance-specific details isolated here so the rest of the app
(orders.py, cli.py) never talks to the SDK directly. This makes it easy to
swap the SDK for raw `requests` calls later without touching other files.
"""

import logging
from typing import Any, Dict, Optional

from binance import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
from requests.exceptions import ConnectionError as RequestsConnectionError
from requests.exceptions import Timeout as RequestsTimeout

logger = logging.getLogger("trading_bot.client")

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Raised for any client-layer failure (auth, network, or API error)."""


class FuturesTestnetClient:
    """
    Wraps python-binance's Client, pinned to the USDT-M Futures Testnet.
    """

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise BinanceClientError(
                "API key and secret are required. Set BINANCE_API_KEY and "
                "BINANCE_API_SECRET environment variables."
            )
        try:
            self._client = Client(api_key, api_secret, testnet=True)
            # Belt-and-braces: explicitly point at the futures testnet host,
            # since SDK defaults have changed across versions.
            self._client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"
        except Exception as exc:  # SDK init rarely fails, but don't assume
            logger.error("Failed to initialize Binance client: %s", exc)
            raise BinanceClientError(f"Failed to initialize Binance client: {exc}") from exc

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """
        Submit an order to Futures Testnet and return the raw API response.

        Raises:
            BinanceClientError: wraps any API, order, or network-level failure.
        """
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }
        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"  # Good-Til-Cancelled, required for LIMIT

        logger.debug("Sending order request: %s", params)

        try:
            response = self._client.futures_create_order(**params)
            logger.debug("Received order response: %s", response)
            return response

        except (BinanceAPIException, BinanceOrderException) as exc:
            logger.error("Binance API rejected the order: %s", exc)
            raise BinanceClientError(f"Binance API error: {exc}") from exc

        except (RequestsConnectionError, RequestsTimeout) as exc:
            logger.error("Network error while placing order: %s", exc)
            raise BinanceClientError(f"Network error: {exc}") from exc

        except Exception as exc:  # last-resort safety net, never let it crash silently
            logger.exception("Unexpected error while placing order")
            raise BinanceClientError(f"Unexpected error: {exc}") from exc

    def get_order_status(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """Fetch the current status of a previously placed order."""
        logger.debug("Querying order status: symbol=%s order_id=%s", symbol, order_id)
        try:
            response = self._client.futures_get_order(symbol=symbol, orderId=order_id)
            logger.debug("Order status response: %s", response)
            return response
        except (BinanceAPIException, BinanceOrderException) as exc:
            logger.error("Binance API error fetching order status: %s", exc)
            raise BinanceClientError(f"Binance API error: {exc}") from exc
        except (RequestsConnectionError, RequestsTimeout) as exc:
            logger.error("Network error fetching order status: %s", exc)
            raise BinanceClientError(f"Network error: {exc}") from exc
