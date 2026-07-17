"""
Custom exceptions for the Binance Trading Bot.
"""

class TradingBotException(Exception):
    """Base exception for all trading bot errors."""
    pass

class ConfigurationError(TradingBotException):
    """Raised when configuration or environment variables are missing/invalid."""
    pass

class ValidationError(TradingBotException):
    """Raised when input validation fails before sending requests."""
    pass

class NetworkError(TradingBotException):
    """Raised when a network or connection issue occurs."""
    pass

class AuthenticationError(TradingBotException):
    """Raised when Binance rejects the API credentials."""
    pass

class BinanceOrderError(TradingBotException):
    """Raised when Binance rejects an order (e.g., insufficient margin, bad lot size)."""
    pass

class APIResponseError(TradingBotException):
    """Raised when the API returns an unexpected response format or generic error."""
    pass
