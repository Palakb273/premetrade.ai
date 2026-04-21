from typing import Optional, Dict, Any

from bot.client import BinanceClient, BinanceClientError
from bot.logging_config import setup_logger

logger = setup_logger("orders")


def place_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> Dict[str, Any]:
    
    logger.info(
        f"Order request → {side} {quantity} {symbol} [{order_type}]"
        + (f" @ {price}" if price else "")
        + (f" stopPrice={stop_price}" if stop_price else "")
    )

    response = client.place_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )

    logger.info(
        f"Order placed ✓ | orderId={response.get('orderId')} "
        f"status={response.get('status')} "
        f"executedQty={response.get('executedQty')} "
        f"avgPrice={response.get('avgPrice')}"
    )

    return response
