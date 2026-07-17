"""
Business logic for formatting and executing trades.
"""
from typing import Dict, Any, Optional
from decimal import Decimal

from .client import BinanceClient
from .exchange_info import ExchangeValidator
from .validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price
)
from .logging_config import logger
from .exceptions import ConfigurationError

class TradingBot:
    """High-level trading bot class for validating and executing orders."""

    def __init__(self, client: BinanceClient):
        self.client = client
        self.exchange_validator = ExchangeValidator()
        self._exchange_info_loaded = False

    def load_exchange_rules(self):
        """Loads exchange info if not already loaded."""
        if not self._exchange_info_loaded:
            raw_info = self.client.fetch_exchange_info()
            self.exchange_validator.load_exchange_info(raw_info)
            self._exchange_info_loaded = True

    def execute_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: Any,
        price: Optional[Any] = None
    ) -> Dict[str, Any]:
        
        logger.info(f"Incoming request: symbol={symbol}, side={side}, type={order_type}, qty={quantity}, price={price}")
        
        # 1. Base Validation
        val_symbol = validate_symbol(symbol)
        val_side = validate_side(side)
        val_order_type = validate_order_type(order_type)
        
        # 2. Exchange Rules Validation
        self.load_exchange_rules()
        rules = self.exchange_validator.get_rules(val_symbol)
        
        if not rules:
            logger.warning(f"Could not find exchange rules for {val_symbol}. Falling back to default precision.")
            step_size = None
            tick_size = None
            min_qty = None
        else:
            step_size = rules["step_size"]
            tick_size = rules["tick_size"]
            min_qty = rules["min_qty"]

        # 3. Precision Validation & Rounding
        val_quantity = validate_quantity(quantity, step_size=step_size, min_qty=min_qty)
        val_price = validate_price(price, val_order_type, tick_size=tick_size)
        
        logger.info("Validated request successfully with exchange rules.")
        
        # 4. Execution
        response = self.client.place_order(
            symbol=val_symbol,
            side=val_side,
            order_type=val_order_type,
            quantity=val_quantity,
            price=val_price
        )
        
        return self._format_response(response)

    def _format_response(self, api_response: Dict[str, Any]) -> Dict[str, Any]:
        """Formats the raw API response into a cleaner dictionary."""
        return {
            "order_id": api_response.get("orderId"),
            "status": api_response.get("status"),
            "executed_quantity": api_response.get("executedQty", "0"),
            "average_price": api_response.get("avgPrice") or "N/A",
            "update_time": api_response.get("updateTime")
        }
