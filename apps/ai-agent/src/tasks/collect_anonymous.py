"""Task for collecting anonymous preference from user."""

import logging

from livekit.agents import RunContext
from livekit.agents.llm import function_tool

from .base_collection import BaseCollectionTask

logger = logging.getLogger("tasks.collect_anonymous")


class CollectAnonymousTask(BaseCollectionTask[bool]):
    """Task for collecting whether survey responses should be anonymous."""

    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        self._survey_title = survey_title
        super().__init__(
            instructions=f"""Collect anonymity preference for "{survey_title}".
            Ask if responses should be anonymous or tracked.""",
            is_retry=is_retry,
        )

    def get_initial_prompt(self) -> str:
        return f'Ask if "{self._survey_title}" should be anonymous (encourages honest feedback).'

    def get_retry_prompt(self) -> str:
        return f'Preference unclear. Should "{self._survey_title}" be anonymous? Yes or no.'

    @function_tool
    async def update_anonymous_preference(
        self, ctx: RunContext, user_response: str, is_anonymous: bool
    ) -> None:
        """Update anonymity. Args: user_response, is_anonymous (true/false)."""
        self.ensure_question_asked("update_anonymous_preference")
        logger.info(f"Anonymous: {is_anonymous}")
        self.complete_if_ready(is_anonymous)
