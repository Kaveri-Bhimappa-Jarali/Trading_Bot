# Binance Futures Testnet Trading Bot (Production Grade)

A highly robust, modular, and production-ready Python trading bot for the Binance Futures Testnet (USDT-M). This project implements clean architecture principles, strict financial validation, and rigorous error handling.

## 🚀 Key Features

*   **Precision Financial Validation**: Utilizes Python's `decimal.Decimal` to strictly prevent floating-point calculation errors.
*   **Dynamic Exchange Rules**: Fetches live `exchangeInfo` from Binance to automatically round quantities (`stepSize`) and prices (`tickSize`) before execution, heavily reducing `LOT_SIZE` and `PRICE_FILTER` rejections.
*   **Dependency Injection**: Completely decoupled components. `BinanceClient` does not rely on global environments, enhancing testability.
*   **Resilience & Retries**: Implements exponential backoff retries using the `tenacity` library to survive transient network partitions.
*   **Robust Logging**: Employs `RotatingFileHandler` alongside contextual tracking (`request_id`) to trace lifecycles across components without leaking sensitive credentials.
*   **Custom Exception Hierarchy**: Granular error types (`NetworkError`, `ValidationError`, `BinanceOrderError`) prevent raw stack traces from leaking to the CLI UX.

## 📁 Folder Structure

```text
trading_bot/
│
├── bot/
│   ├── __init__.py          # Package exports
│   ├── client.py            # API Communication & Retry Layer
│   ├── orders.py            # Trading logic, Exchange Rule coordination
│   ├── validators.py        # Strict Decimal validation regex rules
│   ├── exchange_info.py     # Caches and parses Binance lot/tick rules
│   ├── logging_config.py    # Rotating & Contextual Log injection
│   └── exceptions.py        # Custom exception classes
│
├── tests/                   # Pytest suite
│   ├── test_client.py
│   └── test_validators.py
│
├── logs/                    # Auto-generated runtime logs
├── cli.py                   # Command Line Interface UX
├── requirements.txt         # Project dependencies
├── .env.example             # Environment template
└── README.md                # Documentation
```

## 🛠 Installation

1.  **Environment Setup**:
    ```bash
    python -m venv venv
    
    # Windows
    venv\Scripts\activate
    
    # macOS/Linux
    source venv/bin/activate
    ```

2.  **Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **API Keys**:
    Create a `.env` file from the example template:
    ```bash
    cp .env.example .env
    ```
    Add your keys from the [Binance Futures Testnet Dashboard](https://testnet.binancefuture.com/).

## 💻 Usage

### Interactive Menu
Simply run the script with no arguments to trigger the CLI wizard.
```bash
python cli.py
```

### CLI Mode
```bash
# Market Order
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.05

# Limit Order
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 115000
```

## ⚙️ Architecture

*   **CLI Layer**: Parses raw strings, loads `.env`, instantiates dependencies, handles visual UX.
*   **TradingBot Layer**: Receives raw strings, triggers Validation, requests Exchange Info, coordinates rounding, and formats final output.
*   **Validator Layer**: Casts inputs to `Decimal`. Rejects `NaN`, `Infinity`, negative numbers, and invalid symbols.
*   **Client Layer**: Pure API interaction. Authenticates, applies `@retry` decorators for `NetworkError`s, and translates raw `BinanceAPIException`s into domain-specific exceptions.

## 🧪 Testing

To run the unit tests:
```bash
pytest tests/
```

## ⚠️ Troubleshooting
Check the `logs/trading.log` file. All actions are logged with a unique `[request_id]`.
