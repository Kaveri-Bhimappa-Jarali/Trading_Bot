"""
Logging configuration with Contextual ID and RotatingFileHandler.
"""
import logging
import uuid
from logging.handlers import RotatingFileHandler
from pathlib import Path
from contextvars import ContextVar

# Context variable to store a unique request ID for tracing
request_id_var: ContextVar[str] = ContextVar("request_id", default="")

class ContextFilter(logging.Filter):
    """Injects the request_id into the log record."""
    def filter(self, record):
        record.request_id = request_id_var.get()
        return True

def setup_logger() -> logging.Logger:
    """Configures the logger with RotatingFileHandler and ContextFilter."""
    logger = logging.getLogger("TradingBot")
    
    if logger.handlers:
        return logger

    logger.setLevel(logging.INFO)
    
    # Format: Timestamp | Level | RequestID | Module | Function | Message
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | [%(request_id)s] | %(module)s.%(funcName)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    log_filter = ContextFilter()

    # Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.addFilter(log_filter)
    logger.addHandler(console_handler)

    # Rotating File Handler (10MB per file, max 5 files)
    log_dir = Path(__file__).parent.parent / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "trading.log"
    
    file_handler = RotatingFileHandler(
        log_file, maxBytes=10*1024*1024, backupCount=5
    )
    file_handler.setFormatter(formatter)
    file_handler.addFilter(log_filter)
    logger.addHandler(file_handler)

    return logger

logger = setup_logger()
