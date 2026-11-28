"""
Budget tools: set a monthly limit for a category, and check what is left.

check_budget reads the expenses too, so it compares spending with the limit.
"""

from shared.store import load, save
from shared.logging_config import get_logger

logger = get_logger(__name__)

def set_budget(category: str, monthly_limit: float) -> str:
    """Set the monthly spending limit for a category, such as food or travel."""
    logger.info("Tool set_budget started")
    data = load()
    data["budgets"][category.lower()] = monthly_limit
    save(data)
    logger.info("Tool set_budget completed")
    return f"Budget for {category} set to {monthly_limit} per month."


def check_budget(category: str) -> str:
    """Show the limit, the amount spent so far, and what is left for a category."""
    logger.info("Tool check_budget started")
    data = load()
    key = category.lower()
    limit = data["budgets"].get(key)
    if limit is None:
        logger.info("Tool check_budget completed: no budget is configured")
        return f"No budget set for {category}."
    spent = sum(e["amount"] for e in data["expenses"] if e["category"] == key)
    logger.info("Tool check_budget completed")
    return f"{category}: limit {limit}, spent {spent}, left {limit - spent}."
