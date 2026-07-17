import os
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException

def test_keys():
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

    print("Testing API Key...")

    for is_testnet in [True, False]:
        print(f"\n--- Testing on {'TESTNET' if is_testnet else 'MAINNET'} ---")
        client = Client(api_key, api_secret, testnet=is_testnet)
        
        # Test Spot
        try:
            client.get_account()
            print("[SPOT] SUCCESS: API Key is valid for Spot trading.")
        except BinanceAPIException as e:
            print(f"[SPOT] FAILED: {e}")
        except Exception as e:
            print(f"[SPOT] FAILED: {e}")
            
        # Test Futures
        try:
            client.futures_account()
            print("[FUTURES] SUCCESS: API Key is valid for Futures trading.")
        except BinanceAPIException as e:
            print(f"[FUTURES] FAILED: {e}")
        except Exception as e:
            print(f"[FUTURES] FAILED: {e}")

if __name__ == "__main__":
    test_keys()
