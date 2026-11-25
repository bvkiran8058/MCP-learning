**Problem statement:** Build a personal expense assistant. You log spending and set a monthly budget, then ask questions in plain English, such as "I spent 450 on food today, how much budget is left?"

**Two servers, two tools each, running over HTTP (not terminal):**

- **Expense server (port 8001)**
  - `add_expense(item, amount, category)`: records a spending entry.
  - `list_expenses(category)`: returns the entries, optionally filtered by category.
- **Budget server (port 8002)**
  - `set_budget(category, monthly_limit)`: sets a monthly limit for a category.
  - `check_budget(category)`: returns the limit, the amount spent so far, and what's left.

Each server runs as its own process using the streamable HTTP transport, so the client connects to a URL instead of starting a subprocess.

**Stack:**
- **MCP:** both servers, built with the MCP v2 `MCPServer` API as before.
- **LangChain:** `langchain-mcp-adapters` connects to both URLs and gives the agent all four tools.
- **Gemini:** the LLM, through `langchain-google-genai`, decides which tools to call and in what order.

**Done when these work:**
1. "Set my food budget to 5000" saves the budget.
2. "I spent 450 on lunch, category food" records the expense and the agent reports what's left.
3. "How much have I spent on food?" uses `list_expenses` and the budget tool together and gives one answer.

**Learning point:** the agent has to combine tools from two different servers in one answer. The servers don't know about each other. LangChain and Gemini do the joining.