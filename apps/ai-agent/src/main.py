"""Main entry point for the AI agent server."""

from livekit import agents
from livekit.plugins import silero

from .agents.registry import create_agent
from .config import server
from .factory import SessionFactory
from .models.session import SessionMetadata
from .utils.logging_handlers import attach_transcript_logging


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
    attach_transcript_logging(session)

    await session.start(agent, room=ctx.room, room_options=session_factory.room_options)
    await ctx.connect()


if __name__ == "__main__":
    agents.cli.run_app(server)
