"""
Call an agent that is running over A2A.

The supervisor uses ask_agent() to send a question to a sub-agent and get its answer text.
"""

from a2a.client import ClientConfig, ClientFactory
from a2a.helpers.proto_helpers import get_message_text, new_text_message
from a2a.types import SendMessageRequest

from shared.logging_config import get_logger

logger = get_logger(__name__)


async def ask_agent(port: int, question: str) -> str:
    """Send a question to the A2A agent on this port and return the text of its answer."""
    logger.info("Sending A2A request to agent endpoint on port %d", port)
    factory = ClientFactory(ClientConfig(streaming=False))
    client = await factory.create_from_url(f"http://127.0.0.1:{port}")
    answer_parts = []
    async for response in client.send_message(SendMessageRequest(message=new_text_message(question))):
        if response.HasField("message"):
            answer_parts.append(get_message_text(response.message))
    answer = "\n".join(answer_parts)
    logger.info("Received A2A response from port %d (%d characters)", port, len(answer))
    return answer
