"""
Budget MCP server definition: its name, port, and which tools need which scope.

Run it with:  python run_mcp_server.py budget
"""

from mcp_servers.base import ServerSpec, Tool
from mcp_servers.budget.tools import check_budget, set_budget

SPEC = ServerSpec(
    name="budget-server",
    port=8002,
    instructions="Sets monthly spending limits per category and reports how much is left.",
    tools=(
        Tool(set_budget, scope="budget:write"),
        Tool(check_budget, scope="budget:read"),
    ),
)
