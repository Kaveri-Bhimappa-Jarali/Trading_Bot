"""
Module for fetching and managing Binance Exchange Information.
"""
from decimal import Decimal
from typing import Dict, Any, Optional
from .logging_config import logger

class ExchangeValidator:
    """Handles parsing of exchange rules for a symbol."""
    
    def __init__(self):
        # symbol -> rules mapping
        self._rules = {}

    def load_exchange_info(self, raw_info: Dict[str, Any]):
        """Parses the raw /fapi/v1/exchangeInfo response."""
        for symbol_data in raw_info.get("symbols", []):
            symbol = symbol_data["symbol"]
            filters = symbol_data.get("filters", [])
            
            rules = {
                "step_size": Decimal("0.001"),  # Default fallbacks
                "tick_size": Decimal("0.1"),
                "min_qty": Decimal("0.001"),
            }
            
            for f in filters:
                if f["filterType"] == "LOT_SIZE":
                    rules["step_size"] = Decimal(f["stepSize"])
                    rules["min_qty"] = Decimal(f["minQty"])
                elif f["filterType"] == "PRICE_FILTER":
                    rules["tick_size"] = Decimal(f["tickSize"])
                    
            self._rules[symbol] = rules
            
    def get_rules(self, symbol: str) -> Optional[Dict[str, Decimal]]:
        """Returns the rules for a symbol if loaded."""
        return self._rules.get(symbol)
