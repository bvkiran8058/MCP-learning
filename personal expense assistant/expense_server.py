"""
Expense server (mcp.server.fastmcp, streamable HTTP on port 8001).
"""

from mcp.server.fastmcp import FastMCP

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
    mcp.run(transport="streamable-http")