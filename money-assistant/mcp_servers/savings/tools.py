"""
Savings tools: add money to a savings goal, and check progress toward it.
"""

from shared.store import load, save
from shared.logging_config import get_logger

logger = get_logger(__name__)

def add_to_savings(goal: str, amount: float, target: float = 0) -> str:
    """Add money to a savings goal. Pass a target the first time to say how much the goal needs."""
    logger.info("Tool add_to_savings started")
    data = load()
    entry = data["savings"].setdefault(goal.lower(), {"saved": 0, "target": 0})
    entry["saved"] += amount
    if target:
        entry["target"] = target
    save(data)
    logger.info("Tool add_to_savings completed")
    return f"{goal}: saved {entry['saved']} of {entry['target']}."


def check_savings(goal: str) -> str:
    """Show how much is saved toward a goal, its target, and how much is still needed."""
    logger.info("Tool check_savings started")
    data = load()
    entry = data["savings"].get(goal.lower())
    if entry is None:
        logger.info("Tool check_savings completed: goal not found")
        return f"No savings goal named {goal}."
    still_needed = max(entry["target"] - entry["saved"], 0)
    logger.info("Tool check_savings completed")
    return f"{goal}: saved {entry['saved']}, target {entry['target']}, still needed {still_needed}."
