"""
Expense tools: record one expense, and list expenses.

These are plain functions. The expense server (server.py in this folder) turns them into MCP tools.
"""

from shared.store import load, save
from shared.logging_config import get_logger

logger = get_logger(__name__)

def add_expense(item: str, amount: float, category: str) -> str:
    """Record one expense. Use this when the user says they spent money on something."""
    logger.info("Tool add_expense started")
    data = load()
    data["expenses"].append({"item": item, "amount": amount, "category": category.lower()})
    save(data)
    logger.info("Tool add_expense completed")
    return f"Recorded {item} for {amount} in {category}."


def list_expenses(category: str = "") -> str:
    """List recorded expenses, optionally only one category, with their total."""
    logger.info("Tool list_expenses started")
    data = load()
    rows = [e for e in data["expenses"] if not category or e["category"] == category.lower()]
    if not rows:
        logger.info("Tool list_expenses completed: no matching expenses")
        return "No expenses found."
    lines = [f"{e['item']}: {e['amount']} ({e['category']})" for e in rows]
    total = sum(e["amount"] for e in rows)
    logger.info("Tool list_expenses completed (%d matching entries)", len(rows))
    return "\n".join(lines) + f"\nTotal: {total}"
