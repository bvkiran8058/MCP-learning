"""
Savings agent: records money put toward savings goals and reports progress.

It uses one MCP server (savings) and is exposed over A2A on port 9002.
"""

from agents.base import AgentSpec

SPEC = AgentSpec(
    name="savings",
    description="Adds money to savings goals and reports how close the user is to each goal.",
    instructions=(
        "You help track savings goals. Add money when the user puts it toward a goal, "
        "and report progress toward the target. Answer briefly and include the numbers."
    ),
    servers=("savings",),
    token_env="SAVINGS_TOKEN",
    a2a_port=9002,
)
