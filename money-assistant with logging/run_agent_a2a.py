"""
Start one agent over A2A, by its name from agents/registry.py.

Usage:
    python run_agent_a2a.py spending
    python run_agent_a2a.py savings

Start the MCP servers the agent uses first, then start the agent.
"""

import sys

from a2a_bridge.server import serve
from agents.registry import AGENTS
from shared.logging_config import get_logger

logger = get_logger(__name__)

def main() -> None:
    """Read the agent name from the command line and serve it over A2A."""
    spec = AGENTS.get(sys.argv[1]) if len(sys.argv) == 2 else None
    # spec = AGENTS.get("spending")
    if spec is None or spec.a2a_port is None:
        names = [name for name, a in AGENTS.items() if a.a2a_port]
        print(f"Usage: python run_agent_a2a.py <{' | '.join(names)}>")
        sys.exit(1)
    logger.info("Selected A2A agent: %s", spec.name)
    serve(spec)


if __name__ == "__main__":
    main()
