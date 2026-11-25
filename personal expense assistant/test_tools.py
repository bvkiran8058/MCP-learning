"""
Test the four tool functions directly. No servers are started.
Writes test_data.json into this folder so you can open it after the run.
"""

import os
from pathlib import Path

HERE = Path(__file__).parent
DATA_PATH = HERE / "test_data.json"

# Start clean: remove the file from the last run, if any.
if DATA_PATH.exists():
    DATA_PATH.unlink()

# Point storage at the test file BEFORE importing the tools.
os.environ["EXPENSE_DATA"] = str(DATA_PATH)

from budget_tools import check_budget, set_budget
from expense_tools import add_expense, list_expenses

print(set_budget("food", 5000))
print(add_expense("lunch", 450, "food"))
print(add_expense("lunch", 50, "food"))
print(add_expense("lunch", 5000, "food"))
print(add_expense("bus", 40, "travel"))
print(list_expenses())
print(check_budget("food"))
print(check_budget("travel"))

print(f"\nData saved to: {DATA_PATH}")