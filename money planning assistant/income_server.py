"""
Income server (mcp.server.fastmcp, streamable HTTP on port 8003).
"""

from mcp.server.fastmcp import FastMCP

from income_tools import add_income, total_income

mcp = FastMCP(
    "income-server",
    instructions="Records money received (salary, freelance, other) and reports the total income.",
    host="127.0.0.1",
    port=8003,
)

mcp.tool()(add_income)
mcp.tool()(total_income)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
