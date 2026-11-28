"""
Savings tools: add money to a savings goal, and check progress toward it.
"""

from shared.store import load, save


def add_to_savings(goal: str, amount: float, target: float = 0) -> str:
    """Add money to a savings goal. Pass a target the first time to say how much the goal needs."""
    data = load()
    entry = data["savings"].setdefault(goal.lower(), {"saved": 0, "target": 0})
    entry["saved"] += amount
    if target:
        entry["target"] = target
    save(data)
    return f"{goal}: saved {entry['saved']} of {entry['target']}."


def check_savings(goal: str) -> str:
    """Show how much is saved toward a goal, its target, and how much is still needed."""
    data = load()
    entry = data["savings"].get(goal.lower())
    if entry is None:
        return f"No savings goal named {goal}."
    still_needed = max(entry["target"] - entry["saved"], 0)
    return f"{goal}: saved {entry['saved']}, target {entry['target']}, still needed {still_needed}."
