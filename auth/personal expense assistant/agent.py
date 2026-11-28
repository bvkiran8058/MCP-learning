"""
Gemini client for the two HTTP MCP servers. No LangChain tool wrappers.

- init_chat_model creates the Gemini model.
- Each MCP tool's name, description and input schema are passed to the model
  with bind_tools, as they come from the server.
- This script runs the tool loop: when the model asks for a tool call, it runs
  that call on the right MCP server and sends the result back.

Opens TWO fastmcp Client sessions at the same time, one per server:
  - expense server (http://127.0.0.1:8001/mcp): add_expense, list_expenses
  - budget server  (http://127.0.0.1:8002/mcp): set_budget, check_budget

Setup:
    pip install fastmcp langchain langchain-google-genai python-dotenv

Create a .env file next to this script (see .env.example):
    GOOGLE_API_KEY=your-key

Run the servers first (expense_server.py and budget_server.py), then:
    python3 langchain_agent.py
"""

import asyncio
import os
import sys
from contextlib import AsyncExitStack

from dotenv import load_dotenv
from fastmcp import Client
from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

# Read GOOGLE_API_KEY (and optional GEMINI_MODEL) from the .env file.
load_dotenv()

SERVER_URLS = {
    "expense": "http://127.0.0.1:8001/mcp",
    "budget": "http://127.0.0.1:8002/mcp",
}
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
AGENT_TOKEN = os.environ.get("AGENT_TOKEN", "")
MAX_ROUNDS = 10


async def connect_servers(stack: AsyncExitStack) -> dict[str, dict]:
    """Open one authenticated session per server. Returns each server's client, description and tools."""
    servers = {}
    for label, url in SERVER_URLS.items():
        client = await stack.enter_async_context(Client(url, auth=AGENT_TOKEN))
        servers[label] = {
            "client": client,
            "description": client.initialize_result.instructions or "",
            "tools": await client.list_tools(),
        }
    return servers


def build_system_prompt(servers: dict[str, dict]) -> str:
    """Describe each server and its tools to the model."""
    lines = ["You help manage a personal expense budget. You have these MCP servers:"]
    for label, server in servers.items():
        lines.append(f"\nServer '{label}': {server['description']}")
        for tool in server["tools"]:
            lines.append(f"  - {tool.name}: {tool.description}")
    return "\n".join(lines)


def build_tool_schemas(servers: dict[str, dict]) -> list[dict]:
    """Pass each MCP tool to the model as-is: name, description and input schema."""
    tool_schemas = []
    for server in servers.values():
        for tool in server["tools"]:
            tool_schemas.append(
                {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.inputSchema,
                }
            )
    return tool_schemas


def find_client(servers: dict[str, dict], tool_name: str):
    """Return the client of the server that owns this tool."""
    for server in servers.values():
        if any(t.name == tool_name for t in server["tools"]):
            return server["client"]
    raise ValueError(f"No server has a tool named {tool_name!r}")


async def run_agent(model, servers: dict[str, dict], question: str) -> str:
    """Ask the model, run any tool calls on the MCP servers, and repeat until it answers."""
    tool_schemas = build_tool_schemas(servers)
    llm = model.bind_tools(tool_schemas)
    messages = [SystemMessage(content=build_system_prompt(servers)), HumanMessage(content=question)]

    for _ in range(MAX_ROUNDS):
        ai_message = await llm.ainvoke(messages)
        messages.append(ai_message)
        if not ai_message.tool_calls:
            return ai_message.content

        for call in ai_message.tool_calls:
            client = find_client(servers, call["name"])
            result = await client.call_tool(call["name"], call["args"], raise_on_error=False)
            text = "\n".join(block.text for block in result.content if hasattr(block, "text"))
            print(f"  [tool] {call['name']}({call['args']}) -> {text}")
            messages.append(ToolMessage(content=text, tool_call_id=call["id"]))

    return "Stopped: the model did not finish within the allowed number of steps."


async def main() -> None:
    question = " ".join(sys.argv[1:]) or (
        "Set my food budget to 5000, then I spent 450 on lunch under food. "
        "How much budget is left for food?"
    )
    async with AsyncExitStack() as stack:
        servers = await connect_servers(stack)
        print("Connected servers:", {k: [t.name for t in v["tools"]] for k, v in servers.items()})

        if not os.environ.get("GOOGLE_API_KEY"):
            print("\nAdd GOOGLE_API_KEY to your .env file to run the Gemini agent.")
            return
        if not AGENT_TOKEN:
            print("\nAdd AGENT_TOKEN to your .env file. The servers refuse requests without it.")
            return

        model = init_chat_model(f"google_genai:{GEMINI_MODEL}", temperature=0)
        answer = await run_agent(model, servers, question)
        print("\nAnswer:", answer)


if __name__ == "__main__":
    asyncio.run(main())