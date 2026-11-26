"""
Savings server (mcp.server.fastmcp, streamable HTTP on port 8004).
"""

from mcp.server.fastmcp import FastMCP

from savings_tools import add_to_savings, check_savings

mcp = FastMCP(
    "savings-server",
    instructions="Tracks money put aside toward named savings goals and how close each goal is.",
    host="127.0.0.1",
    port=8004,
)

mcp.tool()(add_to_savings)
mcp.tool()(check_savings)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
