"""Setup Udemate logger to display stdout and write messages to log files."""

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from logging import FileHandler, Formatter, Logger, StreamHandler
from pathlib import Path

LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


def setup_logging() -> logging.Logger:
    """Configure and return the console logger for Udemate."""
    logger: Logger = logging.getLogger("udemate")
    logger.setLevel(logging.DEBUG)
    if not logger.handlers:
        stream_handler: StreamHandler = logging.StreamHandler()
        stream_handler.setLevel(logging.DEBUG)
        stream_handler.setFormatter(Formatter(LOG_FORMAT))
        logger.addHandler(stream_handler)
    return logger


@contextmanager
def log_to_file(logger: Logger, log_path: Path) -> Iterator[None]:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    handler: FileHandler = FileHandler(log_path, encoding="utf-8")
    handler.setLevel(logging.DEBUG)
    handler.setFormatter(Formatter(LOG_FORMAT))
    logger.addHandler(handler)
    try:
        yield
    finally:
        logger.removeHandler(handler)
        handler.close()
