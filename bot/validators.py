"""
Validation logic for trading inputs enforcing Decimal precision.
"""
import re
import math
from decimal import Decimal, InvalidOperation, ROUND_DOWN
from typing import Optional

from .exceptions import ValidationError

# Regex: strictly uppercase alphanumeric, 6-20 characters
SYMBOL_REGEX = re.compile(r"^[A-Z0-9]{6,20}$")

def validate_symbol(symbol: str) -> str:
    if not isinstance(symbol, str):
        raise ValidationError("Symbol must be a string.")
    
    symbol = symbol.strip().upper()
    if not SYMBOL_REGEX.match(symbol):
        raise ValidationError(f"Invalid symbol format: {symbol}. Must be 6-20 uppercase letters/numbers.")
    
    return symbol

def validate_side(side: str) -> str:
    side = str(side).strip().upper()
    if side not in ["BUY", "SELL"]:
        raise ValidationError(f"Invalid side '{side}'. Must be 'BUY' or 'SELL'.")
    return side

def validate_order_type(order_type: str) -> str:
    order_type = str(order_type).strip().upper()
    if order_type not in ["MARKET", "LIMIT"]:
        raise ValidationError(f"Invalid order type '{order_type}'. Must be 'MARKET' or 'LIMIT'.")
    return order_type

def validate_decimal_amount(value, field_name: str) -> Decimal:
    """Converts a value to Decimal and ensures it's a strictly positive number."""
    if value is None or value == "":
        raise ValidationError(f"{field_name} cannot be empty.")
        
    try:
        dec_val = Decimal(str(value))
    except (InvalidOperation, TypeError):
        raise ValidationError(f"{field_name} must be a valid number.")
        
    if dec_val.is_nan() or dec_val.is_infinite():
        raise ValidationError(f"{field_name} cannot be NaN or Infinity.")
        
    if dec_val <= 0:
        raise ValidationError(f"{field_name} must be strictly positive.")
        
    return dec_val

def round_step_size(quantity: Decimal, step_size: Decimal) -> Decimal:
    """Rounds quantity down to the nearest step_size."""
    return (quantity / step_size).quantize(Decimal('1'), rounding=ROUND_DOWN) * step_size

def validate_quantity(quantity, step_size: Optional[Decimal] = None, min_qty: Optional[Decimal] = None) -> Decimal:
    qty = validate_decimal_amount(quantity, "Quantity")
    
    if min_qty and qty < min_qty:
        raise ValidationError(f"Quantity {qty} is below the minimum allowed ({min_qty}).")
        
    if step_size:
        qty = round_step_size(qty, step_size)
        if qty <= 0:
            raise ValidationError("Quantity rounded to zero based on step_size.")
            
    return qty

def validate_price(price, order_type: str, tick_size: Optional[Decimal] = None) -> Optional[Decimal]:
    if order_type != "LIMIT":
        return None
        
    prc = validate_decimal_amount(price, "Price")
    
    if tick_size:
        # Round price to nearest tick_size (down for simplicity, or nearest)
        prc = (prc / tick_size).quantize(Decimal('1'), rounding=ROUND_DOWN) * tick_size
        if prc <= 0:
             raise ValidationError("Price rounded to zero based on tick_size.")
             
    return prc
