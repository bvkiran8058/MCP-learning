"""
Expose any agent over A2A, so other agents (the supervisor) can call it.

Each agent with an a2a_port gets its own server: an agent card (its public description)
and a JSON-RPC endpoint that runs the question through run_tool_agent.

Run one with:  python run_agent_a2a.py spending
"""

import uvicorn
from a2a.helpers.proto_helpers import get_message_text, new_text_message
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandlerV2
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill
from starlette.applications import Starlette

from agents.base import AgentSpec, run_tool_agent
from shared.logging_config import get_logger

logger = get_logger(__name__)

class SpecExecutor(AgentExecutor):
    """Runs each A2A request through one agent and publishes the answer."""

    def __init__(self, spec: AgentSpec):
        """Remember which agent this executor serves."""
        self.spec = spec

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        """Take the question from the A2A message, run the agent, and send back its answer."""
        question = get_message_text(context.message)
        logger.info("A2A request received by agent %s (question length: %d characters)", self.spec.name, len(question))
        answer = await run_tool_agent(self.spec, question)
        await event_queue.enqueue_event(new_text_message(answer, context_id=context.context_id))
        logger.info("A2A response sent by agent %s (%d characters)", self.spec.name, len(answer))

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        """Cancelling a question is not supported in this project."""
        raise NotImplementedError("Cancelling a question is not supported.")


def build_agent_card(spec: AgentSpec) -> AgentCard:
    """The agent card: the public description that other agents read before calling this one."""
    url = f"http://127.0.0.1:{spec.a2a_port}/"
    return AgentCard(
        name=f"{spec.name.title()} Agent",
        description=spec.description,
        version="1.0.0",
        supported_interfaces=[AgentInterface(url=url, protocol_binding="JSONRPC", protocol_version="1.0")],
        capabilities=AgentCapabilities(streaming=False),
        default_input_modes=["text/plain"],
        default_output_modes=["text/plain"],
        skills=[
            AgentSkill(
                id=f"{spec.name}-skill",
                name=spec.name.title(),
                description=spec.description,
                tags=[spec.name],
            )
        ],
    )


def build_app(spec: AgentSpec) -> Starlette:
    """Build the web app that serves one agent over A2A."""
    card = build_agent_card(spec)
    handler = DefaultRequestHandlerV2(
        agent_executor=SpecExecutor(spec),
        task_store=InMemoryTaskStore(),
        agent_card=card,
    )
    routes = []
    routes += create_agent_card_routes(card)
    routes += create_jsonrpc_routes(handler, rpc_url="/")
    return Starlette(routes=routes)


def serve(spec: AgentSpec) -> None:
    """Start the A2A server for an agent. This call blocks until you stop it with Ctrl+C."""
    logger.info("Starting A2A server for agent %s on port %s", spec.name, spec.a2a_port)
    uvicorn.run(build_app(spec), host="127.0.0.1", port=spec.a2a_port)
    logger.info("A2A server for agent %s stopped", spec.name)
