"""
Budget server (streamable HTTP on port 8002), protected by bearer tokens.
"""

import uvicorn
from mcp.server.fastmcp import FastMCP

from auth import TOOL_SCOPES, BearerAuth, load_tokens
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
    app = BearerAuth(mcp.streamable_http_app(), load_tokens(), TOOL_SCOPES)
    uvicorn.run(app, host="127.0.0.1", port=8002)