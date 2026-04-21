import hashlib
import hmac
import os
import time
from urllib.parse import urlencode
from typing import Any, Dict, Optional

import requests
from dotenv import load_dotenv

from bot.logging_config import setup_logger

load_dotenv()

logger = setup_logger("client")

BASE_URL = "https://testnet.binance.vision"


class BinanceClientError(Exception):
    pass


class BinanceClient:
    def __init__(self):
        self.api_key = os.getenv("BINANCE_API_KEY", "").strip()
        self.api_secret = os.getenv("BINANCE_API_SECRET", "").strip()

        if not self.api_key or not self.api_secret:
            raise BinanceClientError(
                "BINANCE_API_KEY and BINANCE_API_SECRET must be set in your .env file."
            )

        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        logger.info("BinanceClient initialized (spot testnet)")

    def _get_server_time(self) -> int:
        try:
            resp = self.session.get(f"{BASE_URL}/api/v3/time", timeout=5)
            return resp.json()["serverTime"]
        except Exception:
            return int(time.time() * 1000)

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        params["recvWindow"] = 60000
        params["timestamp"] = self._get_server_time()
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _post(self, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{BASE_URL}{endpoint}"
        signed_params = self._sign(params)

        logger.debug(f"POST {url} | params: { {k: v for k, v in signed_params.items() if k != 'signature'} }")

        try:
            response = self.session.post(url, data=signed_params, timeout=10)
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Network error: {e}")
            raise BinanceClientError(f"Network error: {e}")
        except requests.exceptions.Timeout:
            logger.error("Request timed out")
            raise BinanceClientError("Request timed out.")

        logger.debug(f"Response [{response.status_code}]: {response.text}")

        try:
            data = response.json()
        except ValueError:
            raise BinanceClientError(f"Unexpected non-JSON response: {response.text}")

        if response.status_code != 200:
            code = data.get("code", response.status_code)
            msg = data.get("msg", "Unknown API error")
            logger.error(f"API error {code}: {msg}")
            raise BinanceClientError(f"API error {code}: {msg}")

        return data

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
    ) -> Dict[str, Any]:
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"

        elif order_type == "STOP_LIMIT":
            params["type"] = "STOP_LOSS_LIMIT"
            params["price"] = price
            params["stopPrice"] = stop_price
            params["timeInForce"] = "GTC"

        logger.info(
            f"Placing order | symbol={symbol} side={side} type={order_type} qty={quantity}"
            + (f" price={price}" if price else "")
            + (f" stopPrice={stop_price}" if stop_price else "")
        )

        return self._post("/api/v3/order", params)