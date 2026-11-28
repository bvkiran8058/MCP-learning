"""
Expense MCP server definition: its name, port, and which tools need which scope.

Run it with:  python run_mcp_server.py expense
"""

from mcp_servers.base import ServerSpec, Tool
from mcp_servers.expense.tools import add_expense, list_expenses

SPEC = ServerSpec(
    name="expense-server",
    port=8001,
    instructions="Records personal expenses and lists them by category.",
    tools=(
        Tool(add_expense, scope="expenses:write"),
        Tool(list_expenses, scope="expenses:read"),
    ),
)
