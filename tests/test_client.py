import pytest
from unittest.mock import patch, MagicMock
from decimal import Decimal
from bot.client import BinanceClient
from bot.exceptions import AuthenticationError, NetworkError, BinanceOrderError
from binance.exceptions import BinanceAPIException, BinanceRequestException

@pytest.fixture
def mock_binance_client():
    with patch('bot.client.Client') as mock:
        yield mock

def test_client_initialization_fails_without_keys():
    with pytest.raises(AuthenticationError):
        BinanceClient("", "")

def test_place_order_success(mock_binance_client):
    client_instance = mock_binance_client.return_value
    client_instance.futures_create_order.return_value = {"orderId": 123, "status": "NEW"}
    
    bot_client = BinanceClient("key", "secret")
    res = bot_client.place_order("BTCUSDT", "BUY", "MARKET", Decimal("0.1"))
    
    assert res["orderId"] == 123
    client_instance.futures_create_order.assert_called_once_with(
        symbol="BTCUSDT", side="BUY", type="MARKET", quantity=0.1
    )

def test_place_order_binance_error(mock_binance_client):
    client_instance = mock_binance_client.return_value
    # Mock a Binance API rejection (e.g., lot size error)
    error = BinanceAPIException(MagicMock(status_code=400), 400, '{"code":-1013,"msg":"Filter failure: LOT_SIZE"}')
    error.code = -1013
    error.message = "Filter failure: LOT_SIZE"
    client_instance.futures_create_order.side_effect = error
    
    bot_client = BinanceClient("key", "secret")
    
    with pytest.raises(BinanceOrderError, match="-1013"):
        bot_client.place_order("BTCUSDT", "BUY", "MARKET", Decimal("0.1"))
