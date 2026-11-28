"""
Start one MCP server by its name from mcp_servers/registry.py.

Usage:
    python run_mcp_server.py expense
    python run_mcp_server.py budget
    python run_mcp_server.py savings

Start the servers that your agents need, each in its own terminal.
"""

import sys

from mcp_servers.base import serve
from mcp_servers.registry import SERVERS
from shared.logging_config import get_logger

logger = get_logger(__name__)

def main() -> None:
    """Read the server name from the command line and run that server."""
    if len(sys.argv) != 2 or sys.argv[1] not in SERVERS:
        print(f"Usage: python run_mcp_server.py <{' | '.join(SERVERS)}>")
        sys.exit(1)
    logger.info("Selected MCP server: %s", sys.argv[1])
    serve(SERVERS[sys.argv[1]])


if __name__ == "__main__":
    main()
