"""
Shared storage for both servers. Data is kept in one JSON file, so the expense
server and the budget server see the same expenses and budgets.
"""

import json
import os
from pathlib import Path

DATA_FILE = Path(os.environ.get("EXPENSE_DATA", Path.home() / "expense_data.json"))


def load() -> dict:
    """Return the stored data, or an empty structure if no file exists yet."""
    if not DATA_FILE.exists():
        return {"expenses": [], "budgets": {}}
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def save(data: dict) -> None:
    """Write the full data structure back to the JSON file."""
    DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")