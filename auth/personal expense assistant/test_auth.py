"""
Checks the auth rules against the running expense and budget servers.
Start both servers first, then run: python test_auth.py
"""

import asyncio
import os

import httpx
from dotenv import load_dotenv
from fastmcp import Client

load_dotenv()

URL = "http://127.0.0.1:8001/mcp"
AGENT = os.environ["AGENT_TOKEN"]
READONLY = os.environ["READONLY_TOKEN"]

HEADERS = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}
WRITE_CALL = {
    "jsonrpc": "2.0", "id": 1, "method": "tools/call",
    "params": {"name": "add_expense", "arguments": {"item": "test", "amount": 1, "category": "test"}},
}


def status_of(token: str | None) -> int:
    headers = dict(HEADERS)
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return httpx.post(URL, json=WRITE_CALL, headers=headers).status_code


async def agent_can_read() -> str:
    # list_expenses only reads, so this test does not change your data.
    async with Client(URL, auth=AGENT) as client:
        result = await client.call_tool("list_expenses", {}, raise_on_error=False)
        return "ok" if not result.is_error else f"refused: {result.content}"


def main() -> None:
    print("no token        ->", status_of(None), "(expect 401)")
    print("wrong token     ->", status_of("wrong-token"), "(expect 401)")
    print("read-only write ->", status_of(READONLY), "(expect 403)")
    print("agent reads     ->", asyncio.run(agent_can_read()), "(expect ok)")


if __name__ == "__main__":
    main()