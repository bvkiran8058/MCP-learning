"""
Test the income and savings tool functions directly. No servers are started.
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

from income_tools import add_income, total_income
from savings_tools import add_to_savings, check_savings

print(add_income("salary", 80000))
print(add_income("freelance", 15000))
print(total_income())
print(add_to_savings("holiday", 5000, 60000))
print(add_to_savings("holiday", 2500))
print(check_savings("holiday"))
print(check_savings("car"))

print(f"\nData saved to: {DATA_PATH}")
