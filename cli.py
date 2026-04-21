#!/usr/bin/env python3
"""
Binance Futures Testnet Trading Bot — CLI Entry Point

Usage examples:
  Market BUY:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  Limit SELL:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000

  Stop-Limit BUY:
    python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.01 --price 68000 --stop-price 67500
"""

import argparse
import sys
from typing import Optional

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logger
from bot.orders import place_order
from bot.validators import ValidationError, validate_all

logger = setup_logger("cli")

# ------------------------------------------------------------------ #
# Pretty printers                                                      #
# ------------------------------------------------------------------ #

DIVIDER = "─" * 55


def print_request_summary(params: dict) -> None:
    print(f"\n{DIVIDER}")
    print("  📋  ORDER REQUEST SUMMARY")
    print(DIVIDER)
    print(f"  Symbol     : {params['symbol']}")
    print(f"  Side       : {params['side']}")
    print(f"  Type       : {params['order_type']}")
    print(f"  Quantity   : {params['quantity']}")
    if params.get("price"):
        print(f"  Price      : {params['price']}")
    if params.get("stop_price"):
        print(f"  Stop Price : {params['stop_price']}")
    print(DIVIDER)


def print_order_response(response: dict) -> None:
    print(f"\n{DIVIDER}")
    print("  ✅  ORDER RESPONSE")
    print(DIVIDER)
    print(f"  Order ID     : {response.get('orderId', 'N/A')}")
    print(f"  Status       : {response.get('status', 'N/A')}")
    print(f"  Symbol       : {response.get('symbol', 'N/A')}")
    print(f"  Side         : {response.get('side', 'N/A')}")
    print(f"  Type         : {response.get('type', 'N/A')}")
    print(f"  Orig Qty     : {response.get('origQty', 'N/A')}")
    print(f"  Executed Qty : {response.get('executedQty', 'N/A')}")
    avg_price = response.get("avgPrice")
    if avg_price and float(avg_price) > 0:
        print(f"  Avg Price    : {avg_price}")
    price = response.get("price")
    if price and float(price) > 0:
        print(f"  Limit Price  : {price}")
    print(f"  Time in Force: {response.get('timeInForce', 'N/A')}")
    print(f"  Update Time  : {response.get('updateTime', 'N/A')}")
    print(DIVIDER)
    print(f"\n  🎉  Order placed successfully!\n")


def print_error(message: str) -> None:
    print(f"\n{DIVIDER}")
    print("  ❌  ERROR")
    print(DIVIDER)
    print(f"  {message}")
    print(DIVIDER + "\n")


# ------------------------------------------------------------------ #
# CLI                                                                  #
# ------------------------------------------------------------------ #

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Market BUY:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

  Limit SELL:
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000

  Stop-Limit BUY:
    python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.01 --price 68000 --stop-price 67500
        """,
    )

    parser.add_argument(
        "--symbol", required=True, help="Trading pair symbol (e.g., BTCUSDT)"
    )
    parser.add_argument(
        "--side", required=True, choices=["BUY", "SELL"], help="Order side: BUY or SELL"
    )
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_LIMIT"],
        help="Order type: MARKET, LIMIT, or STOP_LIMIT",
    )
    parser.add_argument(
        "--quantity", required=True, help="Order quantity (e.g., 0.01)"
    )
    parser.add_argument(
        "--price",
        default=None,
        help="Limit price — required for LIMIT and STOP_LIMIT orders",
    )
    parser.add_argument(
        "--stop-price",
        dest="stop_price",
        default=None,
        help="Stop trigger price — required for STOP_LIMIT orders",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    logger.info(
        f"CLI invoked → symbol={args.symbol} side={args.side} "
        f"type={args.order_type} quantity={args.quantity} "
        f"price={args.price} stop_price={args.stop_price}"
    )

    # ---- Validate input ------------------------------------------------
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as e:
        logger.warning(f"Validation failed: {e}")
        print_error(str(e))
        sys.exit(1)

    print_request_summary(params)

    # ---- Initialize client ---------------------------------------------
    try:
        client = BinanceClient()
    except BinanceClientError as e:
        logger.error(f"Client init failed: {e}")
        print_error(str(e))
        sys.exit(1)

    # ---- Place order ---------------------------------------------------
    try:
        response = place_order(
            client=client,
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
            stop_price=params["stop_price"],
        )
        print_order_response(response)
        logger.info("CLI completed successfully.")

    except BinanceClientError as e:
        logger.error(f"Order placement failed: {e}")
        print_error(str(e))
        sys.exit(1)

    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        print_error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
