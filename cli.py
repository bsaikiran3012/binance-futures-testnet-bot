#!/usr/bin/env python3
"""
CLI entry point for the simplified Binance Futures Testnet trading bot.

Example usage:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
"""

import argparse
import logging
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceClientError, FuturesTestnetClient
from bot.logging_config import setup_logging
from bot.orders import place_order
from bot.validators import ValidationError, validate_order

# Load key/secret from a local .env file if present. Environment variables
# already set in the shell take precedence and are not overridden.
load_dotenv()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"])
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "market", "limit"],
    )
    parser.add_argument("--quantity", required=True, help="Order quantity, e.g. 0.01")
    parser.add_argument(
        "--price",
        required=False,
        default=None,
        help="Limit price. Required if --type LIMIT, ignored/rejected for MARKET.",
    )
    parser.add_argument(
        "--log-level",
        default="DEBUG",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Minimum level written to the log file (default: DEBUG).",
    )
    return parser


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")

    args = build_parser().parse_args()
    logger: logging.Logger = setup_logging(args.log_level)


    # 1. Validate input
    try:
        order = validate_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        logger.error("Invalid input: %s", exc)
        print(f"❌ Invalid input: {exc}")
        return 1

    # 2. Print request summary
    print("=" * 50)
    print("ORDER REQUEST")
    print("=" * 50)
    print(f"Symbol   : {order.symbol}")
    print(f"Side     : {order.side}")
    print(f"Type     : {order.order_type}")
    print(f"Quantity : {order.quantity}")
    if order.price:
        print(f"Price    : {order.price}")
    print("=" * 50)

    # 3. Build the client from environment credentials
    api_key = os.environ.get("BINANCE_API_KEY", "")
    api_secret = os.environ.get("BINANCE_API_SECRET", "")
    try:
        client = FuturesTestnetClient(api_key, api_secret)
    except BinanceClientError as exc:
        logger.error("Client setup failed: %s", exc)
        print(f"❌ Client setup failed: {exc}")
        return 1

    # 4. Place the order
    result = place_order(client, order)

    # 5. Print response / outcome
    print("\nORDER RESPONSE")
    print("=" * 50)
    if result.success:
        print(f"Order ID      : {result.order_id}")
        print(f"Status        : {result.status}")
        print(f"Executed Qty  : {result.executed_qty}")
        print(f"Avg Price     : {result.avg_price}")
        print("=" * 50)
        print("✅ Order placed successfully.")
        return 0
    else:
        print(f"Error: {result.error_message}")
        print("=" * 50)
        print("❌ Order failed.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
