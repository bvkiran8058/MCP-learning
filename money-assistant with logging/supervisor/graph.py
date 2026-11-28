"""
Supervisor built with LangGraph. It is the only agent the user talks to.

How it works:
  - It has one tool per A2A agent, named ask_<agent>. The tool's description comes from the agent's SPEC.
  - The supervisor model reads the question and calls the tools it needs.
  - The "call_agents" node sends each question over A2A and returns the answers.
  - The model reads the answers and either calls more tools or writes the final reply.

Adding a sub-agent: give it an a2a_port in its SPEC. The supervisor picks it up automatically.
"""

from langchain_core.messages import SystemMessage, ToolMessage
from langgraph.graph import END, START, MessagesState, StateGraph

from a2a_bridge.client import ask_agent
from agents.base import build_model
from agents.registry import AGENTS
from shared.logging_config import get_logger

logger = get_logger(__name__)
SUPERVISOR_PROMPT = (
    "You coordinate specialist agents. Split the user's request into parts, ask the agent "
    "that owns each part, then reply with one short combined answer that includes the numbers."
)


def a2a_agents() -> dict:
    """Map each tool name the supervisor can call (ask_<agent>) to its agent spec."""
    return {f"ask_{spec.name}": spec for spec in AGENTS.values() if spec.a2a_port}


def agent_tool(tool_name: str, spec) -> dict:
    """Describe one A2A agent to the model as a tool that takes a question."""
    return {
        "name": tool_name,
        "description": spec.description,
        "parameters": {
            "type": "object",
            "properties": {"question": {"type": "string", "description": "The question for this agent."}},
            "required": ["question"],
        },
    }


def build_supervisor(model=None):
    """Build the LangGraph graph: supervisor node, call_agents node, and the loop between them."""
    agents = a2a_agents()
    tools = [agent_tool(name, spec) for name, spec in agents.items()]
    logger.info("Building supervisor with %d available agent(s)", len(agents))
    llm = (model or build_model()).bind_tools(tools)

    async def supervisor(state: MessagesState):
        """Ask the model what to do next. It either calls agent tools or answers."""
        logger.info("Supervisor: sending model request")
        reply = await llm.ainvoke([SystemMessage(content=SUPERVISOR_PROMPT), *state["messages"]])
        logger.info("Supervisor: model response contains %d agent call(s)", len(reply.tool_calls))
        return {"messages": [reply]}

    async def call_agents(state: MessagesState):
        """Run each requested agent tool over A2A and return the answers as tool messages."""
        results = []
        for call in state["messages"][-1].tool_calls:
            spec = agents.get(call["name"])
            if spec is None:
                logger.warning("Supervisor received request for unavailable agent tool %s", call["name"])
                text = f"No agent is available for {call['name']}."
            else:
                logger.info("Supervisor: calling agent %s over A2A", spec.name)
                text = await ask_agent(spec.a2a_port, call["args"]["question"])
                logger.info("Supervisor: agent %s returned (%d characters)", spec.name, len(text))
            results.append(ToolMessage(content=text, tool_call_id=call["id"]))
        return {"messages": results}

    def route(state: MessagesState):
        """Go to call_agents when the model asked for an agent, otherwise finish."""
        return "call_agents" if state["messages"][-1].tool_calls else END

    graph = StateGraph(MessagesState)
    graph.add_node("supervisor", supervisor)
    graph.add_node("call_agents", call_agents)
    graph.add_edge(START, "supervisor")
    graph.add_conditional_edges("supervisor", route)
    graph.add_edge("call_agents", "supervisor")
    logger.info("Supervisor graph compiled")
    return graph.compile()
