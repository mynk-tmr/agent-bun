"""Task for collecting survey topics from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collect_topics")


class CollectTopicsTask(AgentTask[list[str]]):
    def __init__(self, survey_title: str, estimated_duration: str, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask what main topics the "{survey_title}" survey ({estimated_duration}) should cover.
Encourage 2-5 key areas. When they respond, call update_survey_topics with the extracted topics."""
        )

    @function_tool
    async def update_survey_topics(self, ctx: RunContext, user_response: str, topics: list[str]) -> None:
        """Save the survey topics. Call after user describes topics.
        Args: user_response (what user said), topics (list of extracted topic strings)."""
        clean = [t.strip() for t in (topics or []) if t and t.strip()]
        if not clean:
            raise ToolError("Provide at least one topic.")
        logger.info(f"Survey topics: {clean[:10]}")
        self.complete(clean[:10])
