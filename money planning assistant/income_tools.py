"""
Tools for the income server: add_income and total_income.
"""

from store import load, save


def add_income(source: str, amount: float) -> str:
    """Record money received, such as a salary or freelance payment.

    Args:
        source: Where the money came from, for example "salary".
        amount: The amount received, in rupees.
    """
    data = load()
    data["income"].append({"source": source.lower(), "amount": amount})
    save(data)
    return f"Recorded income from {source.lower()}: {amount}"


def total_income() -> str:
    """Return the total income recorded so far, with a breakdown by source."""
    incomes = load()["income"]
    if not incomes:
        return "No income recorded."

    by_source: dict[str, float] = {}
    for entry in incomes:
        by_source[entry["source"]] = by_source.get(entry["source"], 0) + entry["amount"]

    total = sum(by_source.values())
    lines = [f"{source}: {amount}" for source, amount in by_source.items()]
    return f"Total income: {total}\n" + "\n".join(lines)
