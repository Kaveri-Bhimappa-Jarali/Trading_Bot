"""
Binance API client wrapper with retry logic.
"""
import os
from typing import Dict, Any, Optional
from decimal import Decimal
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from .exceptions import APIResponseError, NetworkError, AuthenticationError, BinanceOrderError
from .logging_config import logger

class BinanceClient:
    """Client for interacting with Binance Futures Testnet."""

    def __init__(self, api_key: str, api_secret: str):
        """
        Initializes the Binance client for Futures Testnet trading.
        """
        if not api_key or not api_secret:
            logger.error("Attempted to initialize BinanceClient without credentials.")
            raise AuthenticationError("API_KEY and API_SECRET are required.")
        
        try:
            use_testnet = os.getenv("BINANCE_USE_TESTNET", "true").lower() == "true"
            self.client = Client(api_key, api_secret, testnet=use_testnet)
            
            # Auto-sync time offset to prevent -1021 Timestamp errors
            import time
            server_time = self.client.futures_time()['serverTime']
            local_time = int(time.time() * 1000)
            self.client.timestamp_offset = server_time - local_time
            
            logger.info(f"BinanceClient (Futures) initialized successfully. testnet={use_testnet}, time_offset={self.client.timestamp_offset}ms")
        except Exception as e:
            logger.error(f"Failed to initialize Binance client: {e}")
            raise NetworkError(f"Initialization failed: {e}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(NetworkError),
        reraise=True
    )
    def fetch_exchange_info(self) -> Dict[str, Any]:
        """Fetches the exchange information rules for Futures."""
        try:
            logger.info("Fetching exchange information...")
            info = self.client.futures_exchange_info()
            logger.info("Exchange information retrieved successfully.")
            return info
        except BinanceRequestException as e:
            logger.warning(f"Network error fetching exchange info: {e}. Retrying...")
            raise NetworkError(f"Network error connecting to Binance: {e}")
        except Exception as e:
            logger.error(f"Unexpected error fetching exchange info: {e}")
            raise APIResponseError(f"Unexpected error: {e}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(NetworkError),
        reraise=True
    )
    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: Decimal,
        price: Optional[Decimal] = None
    ) -> Dict[str, Any]:
        """Places an order on Binance Futures."""
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": float(quantity), # Binance library expects float or string
        }
        
        if order_type == "LIMIT" and price is not None:
            params["price"] = float(price)
            params["timeInForce"] = "GTC"
            
        try:
            logger.info(f"Sending API Request: {order_type} {side} {symbol} qty={quantity} price={price}")
            response = self.client.futures_create_order(**params)
            
            logger.info(f"API Response: orderId={response.get('orderId')} status={response.get('status')}")
            return response
            
        except BinanceAPIException as e:
            # E.g., -2011: Unknown order sent, -1013: INVALID_MESSAGE (lot size, etc.)
            logger.error(f"BinanceAPIException [{e.code}]: {e.message}")
            if e.code == -2015:
                raise AuthenticationError("Invalid API-key, IP, or permissions.")
            raise BinanceOrderError(f"Order rejected by Binance [{e.code}]: {e.message}")
            
        except BinanceRequestException as e:
            logger.warning(f"Network error during order placement: {e}. Retrying...")
            raise NetworkError(f"Network error connecting to Binance: {e}")
            
        except Exception as e:
            logger.error(f"Unexpected error while placing order: {e}")
            raise APIResponseError(f"Unexpected error: {e}")
