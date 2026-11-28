"""
Central settings for the whole project: host, model, data file and token permissions.

Read this first. It answers two questions:
  - Which token is which? (TOKEN_SCOPES: each .env variable and the scopes it grants)
  - Where is the data saved? (DATA_FILE)

To give a new agent MCP access, add its token name here, then add the same name to .env.
"""

import os

from dotenv import load_dotenv

load_dotenv()

HOST = "127.0.0.1"
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
DATA_FILE = os.environ.get("MONEY_DATA")#, os.path.expanduser("~/money_data.json"))
print(DATA_FILE)

TOKEN_SCOPES = {
    "SPENDING_TOKEN": {"expenses:read", "expenses:write", "budget:read", "budget:write"},
    "SAVINGS_TOKEN": {"savings:read", "savings:write"},
}
