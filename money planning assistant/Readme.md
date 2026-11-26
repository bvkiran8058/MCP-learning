**Problem statement:** Build a small money-planning system where two agents work together. The budget agent you already have becomes an A2A agent that other agents can call. A new planner agent asks it for spending data, combines that with income and savings from two new MCP servers, and gives you a monthly plan.

Example question: "How much can I save this month?" The planner gets your income, asks the budget agent how much has been spent, works out what's left, and adds it to your savings goal.

**Parts:**
- **New income server (port 8003), two tools:** `add_income(source, amount)` and `total_income()`.
- **New savings server (port 8004), two tools:** `add_to_savings(goal, amount)` and `check_savings(goal)`, which returns the amount saved against the target.
- **Budget agent, now exposed over A2A:** it still uses the existing expense and budget servers. It publishes an agent card that describes what it can answer, such as spending by category and budget status.
- **Planner agent (new):** uses the two new MCP servers directly. For spending data, it calls the budget agent over A2A instead of calling the expense servers itself.

**Done when these work:**
1. Calling the budget agent over A2A returns its agent card, and a question like "Am I over budget on food?" gets an answer.
2. "How much can I save this month?" uses income from the new server, spending from the budget agent over A2A, and returns a number.
3. "Put that amount toward my holiday goal" adds it to the savings server, and "How close am I to the holiday goal?" reads it back.

**Learning points:**
- **MCP vs A2A:** MCP connects an agent to tools, which only run what they're asked. A2A connects one agent to another. The budget agent reasons on its own, so the planner sends it a request rather than a tool call.
- **Agent card:** the public description that tells other agents what a remote agent can do. The planner reads it before it sends a request.
- **Shared data:** the same JSON file still backs the expense and budget servers, so the budget agent's answers match what you recorded earlier.