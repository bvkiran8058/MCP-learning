"""
Checks the auth rules against the running MCP servers. Start the servers first.

What it checks, for every server in the registry:
  - No token gets 401.
  - A wrong token gets 401.
  - The spending token may not call the savings tool, and gets 403.
  - The savings token may not call the expense tool, and gets 403.

Usage:  python test_auth.py
"""

import os

import httpx
from dotenv import load_dotenv

from mcp_servers.registry import SERVERS

load_dotenv()

HEADERS = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}


def call(url: str, token: str | None, tool: str, arguments: dict) -> int:
    """Send one tools/call request with the given token and return the HTTP status code."""
    headers = dict(HEADERS)
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": arguments}}
    return httpx.post(url, json=body, headers=headers).status_code


def expect(label: str, actual: int, wanted: int) -> None:
    """Print one check and whether it passed."""
    status = "PASS" if actual == wanted else "FAIL"
    print(f"{status}  {label}: got {actual}, expected {wanted}")


def main() -> None:
    """Run every check and print the results."""
    spending = os.environ.get("SPENDING_TOKEN", "")
    savings = os.environ.get("SAVINGS_TOKEN", "")

    for key, spec in SERVERS.items():
        expect(f"{key}: no token", call(spec.url, None, spec.tools[0].name, {}), 401)
        expect(f"{key}: wrong token", call(spec.url, "wrong-token", spec.tools[0].name, {}), 401)

    expense_url = SERVERS["expense"].url
    savings_url = SERVERS["savings"].url
    expect(
        "spending token on a savings tool",
        call(savings_url, spending, "add_to_savings", {"goal": "test", "amount": 1}),
        403,
    )
    expect(
        "savings token on an expense tool",
        call(expense_url, savings, "add_expense", {"item": "test", "amount": 1, "category": "test"}),
        403,
    )


if __name__ == "__main__":
    main()
