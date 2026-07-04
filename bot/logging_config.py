"""
Centralized logging configuration.

Every API request, response, and error is written to a rotating log file
(bot.log) as well as the console (INFO level and above on console, DEBUG
level and above in the file). Keeping this in one place means every module
in the package gets consistent, structured log output.
"""

import logging
import os
from logging.handlers import RotatingFileHandler

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
LOG_FILE = os.path.join(LOG_DIR, "bot.log")


def setup_logging(log_level: str = "DEBUG") -> logging.Logger:
    """
    Configure and return the root logger used across the application.

    Args:
        log_level: Minimum level written to the log file (DEBUG, INFO, ...).

    Returns:
        A configured logger instance named "trading_bot".
    """
    os.makedirs(LOG_DIR, exist_ok=True)

    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.DEBUG)

    # Avoid attaching duplicate handlers if setup_logging() is called twice
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Rotating file handler: 5 files x 1MB, keeps logs from growing unbounded
    file_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=1_000_000, backupCount=5, encoding="utf-8"
    )
    file_handler.setLevel(getattr(logging, log_level.upper(), logging.DEBUG))
    file_handler.setFormatter(formatter)

    # Console handler: keep console output readable, only INFO and above
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger
