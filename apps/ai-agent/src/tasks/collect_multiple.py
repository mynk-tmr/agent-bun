"""Task for collecting multiple attempts preference from user."""

import logging

from livekit.agents import RunContext
from livekit.agents.llm import function_tool

from .base_collection import BaseCollectionTask

logger = logging.getLogger("tasks.collect_multiple")


class CollectMultipleAttemptsTask(BaseCollectionTask[bool]):
    """Task for collecting whether multiple survey attempts should be allowed."""

    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        self._survey_title = survey_title
        super().__init__(
            instructions=f"""Collect multiple attempts preference for "{survey_title}".
            Ask if respondents can take the survey more than once.""",
            is_retry=is_retry,
        )

    def get_initial_prompt(self) -> str:
        return f'Ask if people can take "{self._survey_title}" multiple times (useful for tracking changes).'

    def get_retry_prompt(self) -> str:
        return f'Preference unclear. Can people take "{self._survey_title}" more than once? Yes or no.'

    @function_tool
    async def update_multiple_attempts(
        self, ctx: RunContext, user_response: str, allows_multiple: bool
    ) -> None:
        """Update preference. Args: user_response, allows_multiple (true/false)."""
        self.ensure_question_asked("update_multiple_attempts")
        logger.info(f"Multiple attempts: {allows_multiple}")
        self.complete_if_ready(allows_multiple)
