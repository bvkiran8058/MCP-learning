"""
Shared data storage: one JSON file that every MCP tool reads and writes.

Shape of the data:
  {
    "expenses": [ {"item": ..., "amount": ..., "category": ...}, ... ],
    "budgets":  { "food": 5000, ... },
    "savings":  { "holiday": {"saved": 5000, "target": 60000}, ... }
  }

Tools call load() to read, change the dict, then call save() to write.
"""

import json
import os

from shared.config import DATA_FILE
from shared.logging_config import get_logger

DEFAULTS = {"expenses": [], "budgets": {}, "savings": {}}
logger = get_logger(__name__)


def load() -> dict:
    """Read the data file. Missing sections are filled with empty defaults."""
    data = {}
    if os.path.exists(DATA_FILE):
        logger.info("Loading application data from JSON store")
        with open(DATA_FILE, encoding="utf-8") as f:
            data = json.load(f)
    else:
        logger.info("JSON store does not exist yet; using empty data")
    for section, empty in DEFAULTS.items():
        data.setdefault(section, empty)
    return data


def save(data: dict) -> None:
    """Write the whole data dict to the data file."""
    logger.info("Saving application data to JSON store")
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    logger.info("Application data saved")
