"""
Bearer-token authentication and per-tool authorization for the HTTP MCP servers.

Authentication: the request must carry  Authorization: Bearer <token>  with a known token.
Authorization:  the token's scopes must include the scope that the called tool needs.
"""

import hmac
import json
import os

from dotenv import load_dotenv

load_dotenv()

# The scope each tool needs. A tool missing from this table is refused.
TOOL_SCOPES = {
    "add_expense": "expenses:write",
    "list_expenses": "expenses:read",
    "set_budget": "budget:write",
    "check_budget": "budget:read",
}


def load_tokens() -> dict[str, set[str]]:
    """Map each token from .env to the scopes it grants. No tokens means nothing is allowed."""
    tokens = {}
    agent = os.environ.get("AGENT_TOKEN")
    if agent:
        tokens[agent] = {"expenses:read", "expenses:write", "budget:read", "budget:write"}
    readonly = os.environ.get("READONLY_TOKEN")
    if readonly:
        tokens[readonly] = {"expenses:read", "budget:read"}
    return tokens


class BearerAuth:
    """ASGI wrapper: checks the token, then the scope of any tools/call request."""

    def __init__(self, app, tokens: dict[str, set[str]], tool_scopes: dict[str, str]):
        self.app = app
        self.tokens = tokens
        self.tool_scopes = tool_scopes

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":  # lifespan and other scopes pass straight through
            return await self.app(scope, receive, send)

        headers = {k.decode().lower(): v.decode() for k, v in scope["headers"]}
        auth = headers.get("authorization", "")
        if not auth.startswith("Bearer "):
            return await self._reply(send, 401, "Missing bearer token", challenge=True)

        granted = self._scopes_for(auth[len("Bearer "):])
        if granted is None:
            return await self._reply(send, 401, "Invalid token", challenge=True)

        # Read the whole body so we can see which tool is being called.
        body = b""
        more = True
        while more:
            message = await receive()
            body += message.get("body", b"")
            more = message.get("more_body", False)

        try:
            payload = json.loads(body) if body else None
        except ValueError:
            payload = None

        if isinstance(payload, dict) and payload.get("method") == "tools/call":
            tool = payload.get("params", {}).get("name")
            needed = self.tool_scopes.get(tool)
            if needed is None or needed not in granted:
                return await self._reply(send, 403, f"Token does not allow the tool {tool!r}")

        # Hand the same body to the MCP app, which expects to read it again.
        sent = False

        async def replay():
            nonlocal sent
            if not sent:
                sent = True
                return {"type": "http.request", "body": body, "more_body": False}
            return await receive()

        return await self.app(scope, replay, send)

    def _scopes_for(self, token: str) -> set[str] | None:
        # Compare every token in full, so the timing does not reveal which one matched.
        found = None
        for known, scopes in self.tokens.items():
            if hmac.compare_digest(known.encode(), token.encode()):
                found = scopes
        return found

    async def _reply(self, send, status: int, text: str, challenge: bool = False):
        headers = [(b"content-type", b"text/plain")]
        if challenge:
            headers.append((b"www-authenticate", b'Bearer realm="mcp"'))
        await send({"type": "http.response.start", "status": status, "headers": headers})
        await send({"type": "http.response.body", "body": text.encode()})