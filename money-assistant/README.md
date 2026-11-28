# Money assistant: MCP servers, agents, A2A and a supervisor

A personal money assistant built in layers. Each layer has one job, so you can add a
server, a tool, an agent or a sub-agent without touching the others.

## Folder structure

```
money-assistant/
├── shared/                 # used by everything
│   ├── config.py           # ports, model, data file, token permissions
│   ├── auth.py             # token check (401) and tool scope check (403)
│   └── store.py            # the one JSON data file
├── mcp_servers/            # MCP servers: tools that act on the data
│   ├── base.py             # Tool and ServerSpec classes, build_app, serve
│   ├── registry.py         # list of all servers
│   ├── expense/            # tools.py (functions) + server.py (description, scopes)
│   ├── budget/
│   └── savings/
├── agents/                 # LLM agents that use MCP servers
│   ├── base.py             # AgentSpec, connect_servers, run_tool_agent
│   ├── registry.py         # list of all agents
│   ├── spending_agent.py   # SPEC for the spending agent
│   └── savings_agent.py
├── a2a_bridge/             # A2A glue: expose an agent, or call one
│   ├── server.py
│   └── client.py
├── supervisor/             # LangGraph supervisor that calls the A2A agents
│   └── graph.py
├── run_mcp_server.py       # start one MCP server by name
├── run_agent_a2a.py        # start one agent over A2A by name
├── run_supervisor.py       # ask the supervisor a question
├── test_auth.py            # checks the auth rules on the running servers
├── .env.example
└── requirements.txt
```

## Auth in plain language

Two separate checks happen on every request to an MCP server.

1. **Authentication: who are you?** The request must send `Authorization: Bearer <token>`.
   No token, or an unknown token, gets **401**. This check lives in `shared/auth.py`
   (`BearerAuth`, the first half of its `__call__` method).
2. **Authorization: what may you do?** A known token has **scopes**, such as `expenses:write`.
   Each tool needs one scope. A call to a tool the token has no scope for gets **403**.
   - The token's scopes are in `shared/config.py` (`TOKEN_SCOPES`).
   - The scope each tool needs is in its `server.py` (`Tool(add_expense, scope="expenses:write")`).

The agents hold the tokens, not the supervisor. The supervisor only talks to the agents over A2A.

```
user -> supervisor --A2A--> spending agent --token SPENDING_TOKEN--> expense server (401/403 checked)
                    \--A2A--> savings agent  --token SAVINGS_TOKEN---> savings server  (401/403 checked)
```

## Setup

```
pip install -r requirements.txt
cp .env.example .env          # then fill in GOOGLE_API_KEY and the two tokens
```

Generate each token with:
```
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Run it (one terminal each)

```
python run_mcp_server.py expense
python run_mcp_server.py budget
python run_mcp_server.py savings
python run_agent_a2a.py spending
python run_agent_a2a.py savings
python test_auth.py              # optional: checks the auth rules
python run_supervisor.py "I spent 450 on lunch. How much is left in food?"
```

## Application logs

The application writes a detailed log to `logs/money-assistant.log`. Each line
includes the timestamp, severity, source filename and line number, function, and
event, so you can follow the flow between the supervisor, A2A agents, MCP servers,
and data store. The `logs/` directory is created automatically and is excluded
from Git.

Logs record operational steps, not prompts, tokens, tool arguments, or financial
values. Keep the log file private because it still reveals application activity.

## How to add things

**A new tool** (in an existing server)
1. Write the function in `mcp_servers/<server>/tools.py`. Its docstring is what the model reads.
2. Add `Tool(your_function, scope="<area>:read|write")` to the `tools` tuple in `server.py`.
3. If the scope is new, add it to the right token in `shared/config.py`.

**A new MCP server**
1. Create `mcp_servers/<name>/` with `__init__.py`, `tools.py` and `server.py`.
2. In `server.py`, define `SPEC = ServerSpec(name=..., port=..., instructions=..., tools=(...))`.
3. Import it in `mcp_servers/registry.py` and add it to `SERVERS`.
4. Use a port nobody else uses.

**A new agent** (with its own servers)
1. Create `agents/<name>_agent.py` with `SPEC = AgentSpec(...)`. List its server names in `servers`.
2. Add a token name in `shared/config.py` (`TOKEN_SCOPES`) and in `.env`. Set `token_env` to that name.
3. Import it in `agents/registry.py` and add it to `AGENTS`.
4. Set `a2a_port` so the supervisor can call it, then run `python run_agent_a2a.py <name>`.

The supervisor picks up every agent with an `a2a_port` automatically. No change to `supervisor/graph.py` is needed.

**A new sub-agent under the supervisor** is the same as a new agent with an `a2a_port`.

## Honest limits of this version

- The A2A endpoints have no token check. Only the MCP servers are protected, as the project requires.
  In production, protect A2A the same way.
- The data file is plain JSON on your disk, with no per-user separation.
- Tokens in `.env` are a learning setup. Production needs OAuth and a secret manager.
- The local servers listen on 127.0.0.1 only, so other computers cannot reach them.
