"""
The list of all agents in the project.

To add an agent:
  1. Create agents/<name>_agent.py with an AgentSpec called SPEC.
  2. Import it here and add it to AGENTS.
  3. Add its token name to shared/config.py (TOKEN_SCOPES) and .env.
  4. Set a2a_port in its SPEC if the supervisor should be able to call it.
"""

from agents.savings_agent import SPEC as SAVINGS
from agents.spending_agent import SPEC as SPENDING

AGENTS = {
    "spending": SPENDING,
    "savings": SAVINGS,
}
