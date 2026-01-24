
from livekit import agents
from livekit.plugins import silero

from .config import logger, server
from .factory import AgentFactory, SessionFactory
from .prompts import FRIENDLY_AGENT_PROMPT


def prewarm(proc: agents.JobProcess):
    """Load heavy assets into memory before jobs start."""
    proc.userdata["vad"] = silero.VAD.load()

server.setup_fnc = prewarm

@server.rtc_session(agent_name='himeno')
async def entrypoint(ctx: agents.JobContext):
    session_factory = SessionFactory(vad=ctx.proc.userdata["vad"])
    agent_factory = AgentFactory()

    logger.info('Creating Session and Agent')
    session = session_factory.create_session()
    agent = agent_factory.create(FRIENDLY_AGENT_PROMPT)

    logger.info('Starting the Session')
    await session.start(
        agent,
        room=ctx.room,
        room_options=session_factory.room_options
    )

    logger.info('Connecting to the Room')
    await ctx.connect()
    logger.info("Connection Complete")


if __name__ == "__main__":
    agents.cli.run_app(server)
