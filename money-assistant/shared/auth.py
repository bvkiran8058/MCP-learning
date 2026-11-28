"""
Authentication and authorization for the MCP servers.

Two ideas, kept separate:
  1. AUTHENTICATION ("who are you?"): every request must send  Authorization: Bearer <token>.
     A wrong or missing token gets 401.
  2. AUTHORIZATION ("what may you do?"): a valid token has scopes. Each tool needs one scope.
     A token without that scope gets 403.

This file holds the checking code (BearerAuth) and the token loader (load_tokens).
Which token has which scopes lives in shared/config.py.
"""

import hmac
import json
import os

from shared.config import TOKEN_SCOPES
from shared.logging_config import get_logger

logger = get_logger(__name__)

def load_tokens() -> dict[str, set[str]]:
    """
    Read each token from the environment and map it to its scopes.

    A token that is missing from .env is skipped. If no token is set,
    nothing is allowed, so the server fails closed.
    """
    tokens = {}
    for env_name, scopes in TOKEN_SCOPES.items():
        value = os.environ.get(env_name)
        if value:
            tokens[value] = scopes
    logger.info("Loaded %d configured MCP token(s)", len(tokens))
    return tokens


class BearerAuth:
    """
    A wrapper around the MCP web app. Every request passes through it first.

    Steps for each request:
      1. No "Bearer" header, or an unknown token  -> 401.
      2. A tools/call request for a tool whose scope the token lacks -> 403.
      3. Otherwise the request goes to the MCP app unchanged.
    """

    def __init__(self, app, tokens: dict[str, set[str]], tool_scopes: dict[str, str]):
        """Store the wrapped app, the known tokens and the scope each tool needs."""
        self.app = app
        self.tokens = tokens
        self.tool_scopes = tool_scopes

    async def __call__(self, scope, receive, send):
        """Entry point for every request. Checks the token, then the tool scope."""
        if scope["type"] != "http":  # startup and shutdown messages pass straight through
            return await self.app(scope, receive, send)

        headers = {k.decode().lower(): v.decode() for k, v in scope["headers"]}
        auth = headers.get("authorization", "")
        if not auth.startswith("Bearer "):
            logger.warning("MCP request rejected: missing bearer token")
            return await self._reply(send, 401, "Missing bearer token", challenge=True)

        granted = self._scopes_for(auth[len("Bearer "):])
        if granted is None:
            logger.warning("MCP request rejected: invalid bearer token")
            return await self._reply(send, 401, "Invalid token", challenge=True)

        body = await self._read_body(receive)
        if self._is_forbidden(body, granted):
            tool = _tool_name(body)
            logger.warning("MCP request rejected: token lacks permission for tool %s", tool)
            return await self._reply(send, 403, f"Token does not allow the tool {tool!r}")

        # The MCP app reads the body itself, so hand it the same bytes again.
        logger.info("Authenticated MCP request accepted")
        return await self.app(scope, _replay(body, receive), send)

    def _scopes_for(self, token: str) -> set[str] | None:
        """Return the scopes of a token, or None if the token is unknown."""
        found = None
        for known, scopes in self.tokens.items():
            # Compare every known token in full, so timing does not reveal a partial match.
            if hmac.compare_digest(known.encode(), token.encode()):
                found = scopes
        return found

    async def _read_body(self, receive) -> bytes:
        """Read the whole request body, which may arrive in several pieces."""
        body = b""
        more = True
        while more:
            message = await receive()
            body += message.get("body", b"")
            more = message.get("more_body", False)
        return body

    def _is_forbidden(self, body: bytes, granted: set[str]) -> bool:
        """True when the request calls a tool the token has no scope for."""
        payload = _parse(body)
        if not isinstance(payload, dict) or payload.get("method") != "tools/call":
            return False  # setup and listing requests need only a valid token
        needed = self.tool_scopes.get(_tool_name(body))
        return needed is None or needed not in granted

    async def _reply(self, send, status: int, text: str, challenge: bool = False):
        """Send a short plain-text reply, such as a 401 or 403."""
        headers = [(b"content-type", b"text/plain")]
        if challenge:
            headers.append((b"www-authenticate", b'Bearer realm="mcp"'))
        await send({"type": "http.response.start", "status": status, "headers": headers})
        await send({"type": "http.response.body", "body": text.encode()})


def _parse(body: bytes):
    """Turn the request body into a Python object, or None if it is not JSON."""
    try:
        return json.loads(body) if body else None
    except ValueError:
        return None


def _tool_name(body: bytes) -> str | None:
    """Return the tool name from a tools/call request, or None."""
    payload = _parse(body)
    if isinstance(payload, dict):
        return payload.get("params", {}).get("name")
    return None


def _replay(body: bytes, receive):
    """Build a receive function that first returns the saved body, then the real messages."""
    sent = False

    async def replay():
        """Return the saved body on the first call, then pass on the real receive calls."""
        nonlocal sent
        if not sent:
            sent = True
            return {"type": "http.request", "body": body, "more_body": False}
        return await receive()

    return replay
