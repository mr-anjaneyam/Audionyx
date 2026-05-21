import logging
import sys

from rich.console import Console
from rich.logging import RichHandler


console = Console()

_configured = False


def setup_logger(name: str = "audionyx", level: str = "INFO") -> logging.Logger:
    global _configured
    logger = logging.getLogger(name)

    if not _configured:
        logger.setLevel(getattr(logging, level.upper(), logging.INFO))
        handler = RichHandler(
            console=console,
            show_time=True,
            show_path=False,
            markup=True,
            rich_tracebacks=True,
        )
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
        _configured = True

    return logger


def get_logger(name: str = "audionyx") -> logging.Logger:
    return logging.getLogger(name)
