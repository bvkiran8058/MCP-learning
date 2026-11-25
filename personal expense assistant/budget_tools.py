"""
Tools for the budget server: set_budget and check_budget.
"""

from store import load, save


def set_budget(category: str, monthly_limit: float) -> str:
    """Set the monthly spending limit for a category.

    Args:
        category: The category name, for example "food".
        monthly_limit: The maximum amount to spend per month, in rupees.
    """
    data = load()
    data["budgets"][category.lower()] = monthly_limit
    save(data)
    return f"Budget for {category.lower()} set to {monthly_limit}"


def check_budget(category: str) -> str:
    """Show the budget, the amount spent so far, and what is left for a category.

    Args:
        category: The category name, for example "food".
    """
    data = load()
    key = category.lower()
    if key not in data["budgets"]:
        return f"No budget set for {key}."

    limit = data["budgets"][key]
    spent = sum(e["amount"] for e in data["expenses"] if e["category"] == key)
    return f"{key}: limit {limit}, spent {spent}, left {limit - spent}"