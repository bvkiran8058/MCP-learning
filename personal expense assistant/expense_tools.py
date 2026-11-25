"""
Tools for the expense server: add_expense and list_expenses.
"""

from store import load, save


def add_expense(item: str, amount: float, category: str) -> str:
    """Record a new expense.

    Args:
        item: What was bought, for example "lunch".
        amount: The amount spent, in rupees.
        category: A group name such as "food" or "travel".
    """
    data = load()
    data["expenses"].append({"item": item, "amount": amount, "category": category.lower()})
    save(data)
    return f"Recorded {item}: {amount} in {category.lower()}"


def list_expenses(category: str = "") -> str:
    """List recorded expenses. Leave category empty to list all of them.

    Args:
        category: Optional category to filter by, for example "food".
    """
    expenses = load()["expenses"]
    if category:
        expenses = [e for e in expenses if e["category"] == category.lower()]
    if not expenses:
        return "No expenses found."
    return "\n".join(f"{e['item']}: {e['amount']} ({e['category']})" for e in expenses)