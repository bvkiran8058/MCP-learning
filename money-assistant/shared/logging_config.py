"""Shared file logging for the money assistant."""

import logging
from pathlib import Path

LOGGER_NAME = "money_assistant"
LOG_FILE = Path(__file__).resolve().parents[1] / "logs" / "money-assistant.log"


def get_logger(module_name: str) -> logging.Logger:
    """Return a project logger that writes to one shared file."""
    project_logger = logging.getLogger(LOGGER_NAME)
    if not project_logger.handlers:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        handler.setFormatter(
            logging.Formatter(
                "%(filename)s:%(lineno)d | %(asctime)s | %(levelname)-8s | "
                "%(funcName)s | %(message)s"
            )
        )
        project_logger.setLevel(logging.INFO)
        project_logger.addHandler(handler)
        project_logger.propagate = False

    return logging.getLogger(f"{LOGGER_NAME}.{module_name}")
