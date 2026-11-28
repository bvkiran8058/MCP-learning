"""
Ask the supervisor a question. It calls the A2A agents and prints one combined answer.

Usage:
    python run_supervisor.py "I spent 450 on lunch. How much is left in food?"
    python run_supervisor.py            (uses the default question below)

Start the MCP servers first, then the A2A agents, then run this file.
"""

import asyncio
import sys

from langchain_core.messages import HumanMessage

from agents.base import model_text
from supervisor.graph import build_supervisor

DEFAULT_QUESTION = (
    "I spent 450 on lunch. Set a food budget of 5000 if there is none, then tell me how much is left. "
    "I also put 5000 toward my holiday goal, which needs 60000. How close am I?"
)


async def main() -> None:
    """Run the supervisor graph on the question and print the final answer."""
    question = " ".join(sys.argv[1:]) or DEFAULT_QUESTION
    # try:
    #     graph = build_supervisor()
    #     result = await graph.ainvoke({"messages": [HumanMessage(content=question)]})
    #     answer = model_text(result["messages"][-1].content)
    #     print("\nAnswer:", answer)
    graph = build_supervisor()
    while True:
        question = input("Enter a question: ") or DEFAULT_QUESTION
        if question == "quit":
            break
        result = await graph.ainvoke({"messages": [HumanMessage(content=question)]})
        answer = model_text(result["messages"][-1].content)
        print("\nAnswer:", answer)


if __name__ == "__main__":
    asyncio.run(main())
