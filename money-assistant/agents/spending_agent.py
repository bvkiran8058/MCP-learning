"""
Spending agent: answers questions about expenses and budgets.

It uses two MCP servers (expense and budget) and is exposed over A2A on port 9001,
so the supervisor can call it.
"""

from agents.base import AgentSpec

SPEC = AgentSpec(
    name="spending",
    description="Records expenses and answers questions about budgets: what was spent and what is left.",
    instructions=(
        "You help track personal spending. Record an expense when the user reports one, "
        "and check the budget when asked what is left. Answer briefly and include the numbers."
    ),
    servers=("expense", "budget"),
    token_env="SPENDING_TOKEN",
    a2a_port=9001,
)
