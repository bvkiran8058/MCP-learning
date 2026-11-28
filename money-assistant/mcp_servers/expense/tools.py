"""
Expense tools: record one expense, and list expenses.

These are plain functions. The expense server (server.py in this folder) turns them into MCP tools.
"""

from shared.store import load, save


def add_expense(item: str, amount: float, category: str) -> str:
    """Record one expense. Use this when the user says they spent money on something."""
    data = load()
    data["expenses"].append({"item": item, "amount": amount, "category": category.lower()})
    save(data)
    return f"Recorded {item} for {amount} in {category}."


def list_expenses(category: str = "") -> str:
    """List recorded expenses, optionally only one category, with their total."""
    data = load()
    rows = [e for e in data["expenses"] if not category or e["category"] == category.lower()]
    if not rows:
        return "No expenses found."
    lines = [f"{e['item']}: {e['amount']} ({e['category']})" for e in rows]
    total = sum(e["amount"] for e in rows)
    return "\n".join(lines) + f"\nTotal: {total}"
