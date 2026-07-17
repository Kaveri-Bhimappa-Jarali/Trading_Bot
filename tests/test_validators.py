import pytest
from decimal import Decimal
from bot.validators import validate_symbol, validate_quantity, validate_price, validate_decimal_amount
from bot.exceptions import ValidationError

def test_validate_symbol():
    assert validate_symbol("BTCUSDT") == "BTCUSDT"
    with pytest.raises(ValidationError):
         validate_symbol("btc") # Too short, lowercase
    with pytest.raises(ValidationError):
         validate_symbol("BTC-USDT") # Invalid chars

def test_validate_decimal_amount():
    assert validate_decimal_amount("1.5", "Test") == Decimal("1.5")
    assert validate_decimal_amount(1, "Test") == Decimal("1")
    
    with pytest.raises(ValidationError):
        validate_decimal_amount("abc", "Test")
    with pytest.raises(ValidationError):
        validate_decimal_amount(float('nan'), "Test")
    with pytest.raises(ValidationError):
        validate_decimal_amount(float('inf'), "Test")
    with pytest.raises(ValidationError):
        validate_decimal_amount("-1", "Test")

def test_validate_quantity_with_step_size():
    # 1.15 rounded to nearest 0.1 down is 1.1
    qty = validate_quantity("1.15", step_size=Decimal("0.1"))
    assert qty == Decimal("1.1")
    
    with pytest.raises(ValidationError):
        validate_quantity("0.05", step_size=Decimal("0.1")) # rounds to 0

def test_validate_price():
    prc = validate_price("100.55", order_type="LIMIT", tick_size=Decimal("0.1"))
    assert prc == Decimal("100.5")
    
    assert validate_price("100", order_type="MARKET") is None
