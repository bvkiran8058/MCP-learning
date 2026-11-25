"""
Budget server (mcp.server.fastmcp, streamable HTTP on port 8002).
"""

from mcp.server.fastmcp import FastMCP

from budget_tools import set_budget, check_budget

mcp = FastMCP(
    "budget-server",
    instructions="Sets monthly spending limits per category and reports how much is left.",
    host="127.0.0.1",
    port=8002,
)

mcp.tool()(set_budget)
mcp.tool()(check_budget)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")