"""
Savings MCP server definition: its name, port, and which tools need which scope.

Run it with:  python run_mcp_server.py savings
"""

from mcp_servers.base import ServerSpec, Tool
from mcp_servers.savings.tools import add_to_savings, check_savings

SPEC = ServerSpec(
    name="savings-server",
    port=8003,
    instructions="Tracks savings goals: adds money to a goal and reports progress.",
    tools=(
        Tool(add_to_savings, scope="savings:write"),
        Tool(check_savings, scope="savings:read"),
    ),
)
