"""
Building blocks shared by every MCP server.

- Tool:       one tool function plus the scope a token needs to call it.
- ServerSpec: a server's name, port, instructions and list of tools.
- build_app:  turns a spec into a web app protected by the token check.
- serve:      runs that app with uvicorn.

Adding a server or a tool does not change this file. You only describe them in
the server folders and register them in mcp_servers/registry.py.
"""

from dataclasses import dataclass
from typing import Callable

import uvicorn
from mcp.server.fastmcp import FastMCP

from shared.auth import BearerAuth, load_tokens
from shared.config import HOST
from shared.logging_config import get_logger

logger = get_logger(__name__)

@dataclass(frozen=True)
class Tool:
    """One MCP tool: the function, and the scope a token needs to call it."""

    func: Callable
    scope: str

    @property
    def name(self) -> str:
        """The tool's name as clients see it: the function's name."""
        return self.func.__name__


@dataclass(frozen=True)
class ServerSpec:
    """Everything needed to run one MCP server."""

    name: str
    port: int
    instructions: str
    tools: tuple[Tool, ...]

    @property
    def url(self) -> str:
        """The address agents use to connect to this server."""
        return f"http://{HOST}:{self.port}/mcp"


def build_app(spec: ServerSpec):
    """Create the MCP app for a spec, registers its tools, and wraps it with the token check."""
    mcp = FastMCP(spec.name, instructions=spec.instructions, host=HOST, port=spec.port)
    for tool in spec.tools:
        logger.info("Registering MCP tool %s on server %s", tool.name, spec.name)
        mcp.tool()(tool.func)
    tool_scopes = {tool.name: tool.scope for tool in spec.tools}
    return BearerAuth(mcp.streamable_http_app(), load_tokens(), tool_scopes)


def serve(spec: ServerSpec) -> None:
    """Start the server for a spec. This call blocks until you stop it with Ctrl+C."""
    logger.info("Starting MCP server %s at %s:%d", spec.name, HOST, spec.port)
    uvicorn.run(build_app(spec), host=HOST, port=spec.port)
    logger.info("MCP server %s stopped", spec.name)
