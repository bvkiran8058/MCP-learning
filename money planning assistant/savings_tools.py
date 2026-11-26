"""
Tools for the savings server: add_to_savings and check_savings.
"""

from store import load, save


def add_to_savings(goal: str, amount: float, target: float = 0) -> str:
    """Add money to a savings goal. Pass a target the first time to set the goal amount.

    Args:
        goal: The goal name, for example "holiday".
        amount: The amount to add to the goal, in rupees.
        target: The total amount the goal needs. Only needed when the goal is new or
            you want to change it. Leave as 0 to keep the existing target.
    """
    data = load()
    key = goal.lower()
    entry = data["savings"].setdefault(key, {"saved": 0, "target": 0})
    entry["saved"] += amount
    if target:
        entry["target"] = target
    save(data)
    return f"Added {amount} to {key}. Saved so far: {entry['saved']}"


def check_savings(goal: str) -> str:
    """Show how much has been saved toward a goal and how close it is to the target.

    Args:
        goal: The goal name, for example "holiday".
    """
    data = load()
    key = goal.lower()
    if key not in data["savings"]:
        return f"No savings goal named {key}."

    entry = data["savings"][key]
    saved, target = entry["saved"], entry["target"]
    if not target:
        return f"{key}: saved {saved}, no target set."
    percent = round(saved / target * 100, 1)
    return f"{key}: saved {saved} of {target} ({percent}%), left {target - saved}"
