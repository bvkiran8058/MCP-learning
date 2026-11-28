"""
Building blocks shared by every agent.

- AgentSpec:       an agent's name, description, instructions, MCP servers, token and A2A port.
- connect_servers: opens an authenticated session to each MCP server the agent uses.
- run_tool_agent:  the one loop every MCP agent uses: ask the model, run its tool calls, repeat.

Adding an agent does not change this file. You describe the agent in its own file
and register it in agents/registry.py.
"""

import os
from contextlib import AsyncExitStack
from dataclasses import dataclass

from fastmcp import Client
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

from mcp_servers.registry import SERVERS
from shared.config import GEMINI_MODEL
from shared.logging_config import get_logger

MAX_ROUNDS = 10  # stop after this many model turns, so a loop cannot run forever
logger = get_logger(__name__)


@dataclass(frozen=True)
class AgentSpec:
    """Everything that defines one agent."""

    name: str
    description: str  # what the agent is good at. The supervisor reads this.
    instructions: str  # the agent's system prompt
    servers: tuple[str, ...]  # short names from mcp_servers/registry.py
    token_env: str  # the .env variable holding this agent's MCP token
    a2a_port: int | None = None  # set this to let the supervisor call the agent over A2A


def build_model():
    """Create the Gemini chat model. The key is read from GOOGLE_API_KEY in .env."""
    logger.info("Creating chat model %s", GEMINI_MODEL)
    return init_chat_model(f"google_genai:{GEMINI_MODEL}", temperature=0)


async def connect_servers(stack: AsyncExitStack, agent: AgentSpec) -> dict[str, dict]:
    """
    Open one authenticated session per MCP server the agent uses.

    Each session sends the agent's token. Returns, per server, its client and tool list.
    """
    token = os.environ.get(agent.token_env, "")
    if not token:
        logger.error("Cannot connect agent %s: token variable %s is missing", agent.name, agent.token_env)
        raise RuntimeError(f"{agent.token_env} is missing from .env")

    connections = {}
    for key in agent.servers:
        logger.info("Agent %s connecting to MCP server %s", agent.name, key)
        client = await stack.enter_async_context(Client(SERVERS[key].url, auth=token))
        tools = await client.list_tools()
        connections[key] = {"client": client, "tools": tools}
        logger.info("Connected to MCP server %s; discovered %d tools", key, len(tools))
    return connections


def build_tool_schemas(connections: dict[str, dict]) -> list[dict]:
    """Describe every MCP tool the agent can use, in the form the model expects."""
    schemas = []
    for conn in connections.values():
        for tool in conn["tools"]:
            schemas.append(
                {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.inputSchema,
                }
            )
    logger.info("Built model schemas for %d MCP tools", len(schemas))
    return schemas


def find_client(connections: dict[str, dict], tool_name: str):
    """Return the session of the server that owns this tool."""
    for conn in connections.values():
        if any(t.name == tool_name for t in conn["tools"]):
            return conn["client"]
    raise ValueError(f"No server has a tool named {tool_name!r}")


def model_text(content) -> str:
    """Get plain text from a model reply. Ignores extra fields such as thought signatures."""
    if isinstance(content, str):
        return content
    return "".join(part.get("text", "") for part in content if part.get("type") == "text")


def tool_result_text(result) -> str:
    """Get plain text from an MCP tool result."""
    return "\n".join(block.text for block in result.content if hasattr(block, "text"))


async def run_tool_agent(agent: AgentSpec, question: str, model=None) -> str:
    """
    Answer one question with an agent: the model may call its MCP tools, and this
    loop runs those calls and feeds the results back until the model gives an answer.
    """
    logger.info("Agent %s started a request (question length: %d characters)", agent.name, len(question))
    try:
        async with AsyncExitStack() as stack:
            connections = await connect_servers(stack, agent)
            llm = (model or build_model()).bind_tools(build_tool_schemas(connections))
            messages = [SystemMessage(content=agent.instructions), HumanMessage(content=question)]

            for round_number in range(1, MAX_ROUNDS + 1):
                logger.info("Agent %s: sending model request, round %d/%d", agent.name, round_number, MAX_ROUNDS)
                reply = await llm.ainvoke(messages)
                messages.append(reply)
                if not reply.tool_calls:
                    answer = model_text(reply.content)
                    logger.info("Agent %s finished with a text response (%d characters)", agent.name, len(answer))
                    return answer

                logger.info("Agent %s: model requested %d tool call(s)", agent.name, len(reply.tool_calls))
                for call in reply.tool_calls:
                    logger.info("Agent %s: calling MCP tool %s", agent.name, call["name"])
                    client = find_client(connections, call["name"])
                    result = await client.call_tool(call["name"], call["args"], raise_on_error=False)
                    result_text = tool_result_text(result)
                    logger.info("MCP tool %s returned (%d characters)", call["name"], len(result_text))
                    messages.append(ToolMessage(content=result_text, tool_call_id=call["id"]))

        logger.warning("Agent %s reached the %d-round limit without a final response", agent.name, MAX_ROUNDS)
        return "Stopped: the agent did not finish within the allowed number of steps."
    except Exception:
        logger.exception("Agent %s request failed", agent.name)
        raise
