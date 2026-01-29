"""Task for collecting survey duration from user."""

import logging

from livekit.agents import RunContext
from livekit.agents.llm import function_tool

from .base_collection import BaseCollectionTask

logger = logging.getLogger("tasks.collect_duration")

VALID_DURATIONS = ["1-2 minutes", "3-5 minutes", "5-10 minutes", "10-15 minutes", "15-30 minutes", "30+ minutes"]


class CollectDurationTask(BaseCollectionTask[str]):
    """Task for collecting expected survey duration from user."""

    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        self._survey_title = survey_title
        super().__init__(
            instructions=f"""Collect duration for "{survey_title}" survey.
            Options: {', '.join(VALID_DURATIONS)}. Map response to one of these.""",
            is_retry=is_retry,
        )

    def get_initial_prompt(self) -> str:
        return f'Ask how long "{self._survey_title}" survey should take (1-2 min to 30+ min).'

    def get_retry_prompt(self) -> str:
        return f'Duration unclear. Ask again for "{self._survey_title}": {", ".join(VALID_DURATIONS)}.'

    @function_tool
    async def update_survey_duration(
        self, ctx: RunContext, user_response: str, estimated_duration: str
    ) -> None:
        """Update duration. Args: user_response, estimated_duration (standardized)."""
        self.ensure_question_asked("update_survey_duration")

        duration = (estimated_duration or "").strip()
        if not duration:
            from livekit.agents.llm.tool_context import ToolError
            raise ToolError("Duration cannot be empty.")

        # Match to valid duration
        matched = next((v for v in VALID_DURATIONS if v.lower() in duration.lower() or duration.lower() in v.lower()), None)
        if not matched and any(c.isdigit() for c in duration):
            matched = duration
        if not matched:
            from livekit.agents.llm.tool_context import ToolError
            raise ToolError(f"Invalid duration. Use: {', '.join(VALID_DURATIONS)}")

        logger.info(f"Survey duration: '{matched}'")
        self.complete_if_ready(matched)
