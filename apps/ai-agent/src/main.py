"""Main entry point for the AI agent server."""

import logging

from livekit import agents
from livekit.plugins import silero

from .agents.registry import create_agent
from .config import server
from .factory import SessionFactory
from .models.session import SessionMetadata

logger = logging.getLogger("transcript")


def prewarm(proc: agents.JobProcess):
    """Load heavy assets into memory before jobs start."""
    proc.userdata["vad"] = silero.VAD.load()


server.setup_fnc = prewarm


@server.rtc_session(agent_name="survey-agent")
async def entrypoint(ctx: agents.JobContext):
    """Main entry point that routes to appropriate agent based on metadata."""
    session_factory = SessionFactory(vad=ctx.proc.userdata["vad"])
    metadata = SessionMetadata.from_json_string(ctx.job.metadata or "")

    agent = create_agent(metadata)
    agent.set_room(ctx.room)

    session = session_factory.create_session()

    @session.on("user_input_transcribed")
    def on_user_transcript(transcript):
        if transcript.is_final:
            logger.info(f"[USER] {transcript.transcript}")

    @session.on("conversation_item_added")
    def on_conversation_item(event):
        try:
            item = event.item
            if hasattr(item, "role") and item.role == "assistant":
                if hasattr(item, "content"):
                    parts = []
                    for c in item.content:
                        if hasattr(c, "text"):
                            parts.append(c.text)
                        elif isinstance(c, str):
                            parts.append(c)
                    if parts:
                        logger.info(f"[AGENT] {''.join(parts)}")
        except Exception as e:
            logger.debug(f"conversation_item_added error: {e}")

    await session.start(agent, room=ctx.room, room_options=session_factory.room_options)
    await ctx.connect()


if __name__ == "__main__":
    agents.cli.run_app(server)
