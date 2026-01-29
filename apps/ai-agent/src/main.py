"""Main entry point for the AI agent server."""

from livekit import agents
from livekit.plugins import silero

from .agents import FrontdeskAgent, SurveyExecutionAgent
from .config import logger, server
from .factory import SessionFactory
from .models import SessionMetadata


def prewarm(proc: agents.JobProcess):
    """Load heavy assets into memory before jobs start."""
    proc.userdata["vad"] = silero.VAD.load()


server.setup_fnc = prewarm


@server.rtc_session(agent_name="frontdesk")
async def frontdesk_entrypoint(ctx: agents.JobContext):
    """Entry point for the survey creation agent."""
    session_factory = SessionFactory(vad=ctx.proc.userdata["vad"])

    logger.info("Creating Session and FrontdeskAgent")
    session = session_factory.create_session()
    agent = FrontdeskAgent()
    agent.set_room(ctx.room)

    logger.info("Starting the Survey Creation Session")
    await session.start(
        agent,
        room=ctx.room,
        room_options=session_factory.room_options,
    )

    logger.info("Connecting to the Room")
    await ctx.connect()
    logger.info("Frontdesk Connection Complete")


@server.rtc_session(agent_name="survey-execution")
async def survey_execution_entrypoint(ctx: agents.JobContext):
    """Entry point for the survey execution agent."""
    session_factory = SessionFactory(vad=ctx.proc.userdata["vad"])

    # Parse metadata to get survey template
    metadata = SessionMetadata.from_json_string(ctx.job.metadata or "")

    if not metadata.is_survey_test() or not metadata.template:
        logger.error("Survey execution requires template in metadata")
        return

    logger.info(f"Creating SurveyExecutionAgent for: {metadata.template.title}")
    session = session_factory.create_session()
    agent = SurveyExecutionAgent(template=metadata.template)
    agent.set_room(ctx.room)

    logger.info("Starting the Survey Execution Session")
    await session.start(
        agent,
        room=ctx.room,
        room_options=session_factory.room_options,
    )

    logger.info("Connecting to the Room")
    await ctx.connect()
    logger.info("Survey Execution Connection Complete")


if __name__ == "__main__":
    agents.cli.run_app(server)
