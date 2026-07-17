import os
import time
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException

def test_order():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(base_dir, ".env"),
        os.path.join(base_dir, ".env.example"),
    ]

    api_key, api_secret = "", ""
    for dotenv_path in candidates:
        if os.path.exists(dotenv_path):
            load_dotenv(dotenv_path=dotenv_path, override=False)
            api_key = os.getenv("API_KEY", "").strip()
            api_secret = os.getenv("API_SECRET", "").strip()
            if api_key and api_secret:
                break
                
    if not api_key:
        print("No API keys found.")
        return

    client = Client(api_key, api_secret, testnet=False)
    server_time = client.get_server_time()['serverTime']
    local_time = int(time.time() * 1000)
    client.timestamp_offset = server_time - local_time

    print("Testing with BTCYSDT (Invalid Symbol)...")
    try:
        client.create_test_order(
            symbol="BTCYSDT",
            side="BUY",
            type="MARKET",
            quantity=0.01
        )
        print("BTCYSDT: Success!")
    except BinanceAPIException as e:
        print(f"BTCYSDT Error: {e}")

    print("\nTesting with BTCUSDT (Valid Symbol)...")
    try:
        client.create_test_order(
            symbol="BTCUSDT",
            side="BUY",
            type="MARKET",
            quantity=0.01
        )
        print("BTCUSDT: Success!")
    except BinanceAPIException as e:
        print(f"BTCUSDT Error: {e}")

if __name__ == "__main__":
    test_order()
