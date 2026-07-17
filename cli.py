"""
Command Line Interface for the Trading Bot.
"""
import argparse
import sys
import os
import uuid
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv

from bot import BinanceClient, TradingBot
from bot.exceptions import TradingBotException
from bot.logging_config import request_id_var


def load_environment() -> tuple[str, str]:
    """Load API credentials from .env or .env.example in the project root."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(base_dir, ".env"),
        os.path.join(base_dir, ".env.example"),
    ]

    for dotenv_path in candidates:
        if os.path.exists(dotenv_path):
            load_dotenv(dotenv_path=dotenv_path, override=False)
            api_key = os.getenv("API_KEY", "").strip()
            api_secret = os.getenv("API_SECRET", "").strip()
            if api_key and api_secret:
                return api_key, api_secret

    return "", ""


def print_order_summary(symbol: str, side: str, order_type: str, quantity: str, price: Optional[str]):
    """Prints the order summary before placing it."""
    print("\n------------------------")
    print("Order Summary")
    print("------------------------")
    print(f"Symbol: {symbol}")
    print(f"Side: {side}")
    print(f"Order Type: {order_type}")
    print(f"Quantity: {quantity}")
    if price is not None:
        print(f"Price: {price}")
    print("-" * 24 + "\n")

def print_success(result: dict):
    """Prints a successful order response."""
    time_str = "N/A"
    update_time = result.get('update_time')
    if update_time:
        try:
            # Binance returns time in milliseconds
            time_str = datetime.fromtimestamp(int(update_time) / 1000).strftime('%Y-%m-%d %H:%M:%S')
        except (ValueError, TypeError):
            time_str = str(update_time)

    print(f"Order ID: {result.get('order_id')}")
    print(f"Status: {result.get('status')}")
    print(f"Executed Quantity: {result.get('executed_quantity')}")
    print(f"Average Price: {result.get('average_price')}")
    print(f"Time: {time_str}")
    print("\nSUCCESS\n")

def interactive_menu():
    """Runs an interactive CLI menu."""
    print("\n==================")
    print("Trading Bot")
    print("==================")
    print("1. Market Order")
    print("2. Limit Order")
    print("3. Exit")
    
    choice = input("\nSelect an option (1-3): ").strip()
    
    if choice == '3':
        print("Exiting...")
        sys.exit(0)
        
    if choice not in ['1', '2']:
        print("\nFAILED: Invalid selection.")
        sys.exit(1)
        
    order_type = "MARKET" if choice == '1' else "LIMIT"
    
    symbol = input("Enter Symbol (e.g. BTCUSDT): ").strip().upper()
    side = input("Enter Side (BUY or SELL): ").strip().upper()
    quantity_str = input("Enter Quantity: ").strip()
    
    price_str = None
    if order_type == "LIMIT":
        price_str = input("Enter Price: ").strip()
            
    execute_from_args(symbol, side, order_type, quantity_str, price_str)

def execute_from_args(symbol: str, side: str, order_type: str, quantity: str, price: Optional[str]):
    """Executes the trade given the parameters."""
    print_order_summary(symbol, side, order_type, quantity, price)
    
    # Generate unique request ID for tracing
    req_id = str(uuid.uuid4())[:8]
    request_id_var.set(req_id)
    
    api_key, api_secret = load_environment()

    if not api_key or not api_secret:
        print("Error: API_KEY and API_SECRET must be set in the .env file.")
        print("\nFAILED\n")
        sys.exit(1)

    if api_key.startswith("your_") or api_secret.startswith("your_"):
        print("Error: API_KEY and API_SECRET still contain placeholder values. Replace them in the .env file.")
        print("\nFAILED\n")
        sys.exit(1)
        
    try:
        # Dependency Injection
        client = BinanceClient(api_key=api_key, api_secret=api_secret)
        bot = TradingBot(client)
        
        result = bot.execute_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity, # Passed as string/float, converted to Decimal internally
            price=price
        )
        print_success(result)
        
    except TradingBotException as e:
        # We catch our custom exceptions to provide clean user feedback without stack traces
        print(f"Error [{e.__class__.__name__}]: {e}")
        print("\nFAILED\n")
        sys.exit(1)
    except Exception as e:
        print("An unexpected error occurred. Please check the logs.")
        print("\nFAILED\n")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Binance Futures Trading Bot CLI")
    
    parser.add_argument("--symbol", type=str, help="Trading pair symbol (e.g., BTCUSDT)")
    parser.add_argument("--side", type=str, choices=["BUY", "SELL"], help="Order side: BUY or SELL")
    parser.add_argument("--type", type=str, choices=["MARKET", "LIMIT"], help="Order type: MARKET or LIMIT")
    parser.add_argument("--quantity", type=str, help="Order quantity")
    parser.add_argument("--price", type=str, help="Order price (required for LIMIT orders)")
    
    # Check if no arguments were provided to trigger interactive menu
    if len(sys.argv) == 1:
        interactive_menu()
        return

    args, unknown = parser.parse_known_args()
    
    missing_args = []
    if not args.symbol: missing_args.append("--symbol")
    if not args.side: missing_args.append("--side")
    if not args.type: missing_args.append("--type")
    if not args.quantity: missing_args.append("--quantity")
    
    if missing_args:
        print(f"Missing required arguments: {', '.join(missing_args)}")
        print("\nRun with no arguments for interactive menu, or use -h for help.")
        sys.exit(1)
        
    if args.type == "LIMIT" and args.price is None:
        print("Missing required argument: --price (required for LIMIT orders)")
        sys.exit(1)

    execute_from_args(
        symbol=args.symbol.upper(),
        side=args.side.upper(),
        order_type=args.type.upper(),
        quantity=args.quantity,
        price=args.price
    )

if __name__ == "__main__":
    main()
