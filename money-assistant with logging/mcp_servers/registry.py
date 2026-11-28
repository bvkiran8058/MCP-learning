"""
The list of all MCP servers in the project.

To add a server:
  1. Create a folder under mcp_servers/ with tools.py and server.py.
  2. Import its SPEC here and add it to SERVERS under a short name.
  3. Put that short name in an agent's `servers` list (see agents/).
"""

from mcp_servers.budget.server import SPEC as BUDGET
from mcp_servers.expense.server import SPEC as EXPENSE
from mcp_servers.savings.server import SPEC as SAVINGS

SERVERS = {
    "expense": EXPENSE,
    "budget": BUDGET,
    "savings": SAVINGS,
}
