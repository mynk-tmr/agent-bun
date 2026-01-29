"""Task for collecting survey topics from user."""

import logging

from livekit.agents import RunContext
from livekit.agents.llm import function_tool

from .base_collection import BaseCollectionTask

logger = logging.getLogger("tasks.collect_topics")


class CollectTopicsTask(BaseCollectionTask[list[str]]):
    """Task for collecting survey topics from user."""

    def __init__(self, survey_title: str, estimated_duration: str, is_retry: bool = False) -> None:
        self._survey_title = survey_title
        super().__init__(
            instructions=f"""Collect topics for "{survey_title}" ({estimated_duration}).
            Extract a list of clear, distinct topics from user's response.""",
            is_retry=is_retry,
        )

    def get_initial_prompt(self) -> str:
        return f'Ask what main topics "{self._survey_title}" should cover (2-5 key areas).'

    def get_retry_prompt(self) -> str:
        return f'Topics unclear. Ask again for at least 2-3 specific topics for "{self._survey_title}".'

    @function_tool
    async def update_survey_topics(
        self, ctx: RunContext, user_response: str, topics: list[str]
    ) -> None:
        """Update topics. Args: user_response, topics (list of extracted topics)."""
        self.ensure_question_asked("update_survey_topics")

        clean = [t.strip() for t in (topics or []) if t and t.strip()]
        if not clean:
            from livekit.agents.llm.tool_context import ToolError
            raise ToolError("Provide at least one topic.")

        logger.info(f"Survey topics: {clean[:10]}")
        self.complete_if_ready(clean[:10])
