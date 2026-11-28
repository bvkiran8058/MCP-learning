"""
Expense server (streamable HTTP on port 8001), protected by bearer tokens.
"""

import uvicorn
from mcp.server.fastmcp import FastMCP

from auth import TOOL_SCOPES, BearerAuth, load_tokens
from expense_tools import add_expense, list_expenses

mcp = FastMCP(
    "expense-server",
    instructions="Records personal expenses (item, amount, category) and lists them by category.",
    host="127.0.0.1",
    port=8001,
)

mcp.tool()(add_expense)
mcp.tool()(list_expenses)


if __name__ == "__main__":
    app = BearerAuth(mcp.streamable_http_app(), load_tokens(), TOOL_SCOPES)
    uvicorn.run(app, host="127.0.0.1", port=8001)