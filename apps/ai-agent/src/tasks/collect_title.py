"""Task for collecting survey title from user."""

import logging

from livekit.agents import RunContext
from livekit.agents.llm import function_tool

from .base_collection import BaseCollectionTask

logger = logging.getLogger("tasks.collect_title")


class CollectTitleTask(BaseCollectionTask[str]):
    """Task for collecting survey title from user."""

    def __init__(self, is_retry: bool = False) -> None:
        super().__init__(
            instructions="""Collect survey title. Ask what kind of survey they want.
            Extract a simple, plain text title (no formatting/quotes/special chars).
            Call update_survey_title only after user responds.""",
            is_retry=is_retry,
        )

    def get_initial_prompt(self) -> str:
        return "Ask what kind of survey they'd like to create. Be friendly, give a brief example."

    def get_retry_prompt(self) -> str:
        return "Response unclear. Ask again with examples: customer feedback, employee satisfaction, market research."

    @function_tool
    async def update_survey_title(
        self, ctx: RunContext, survey_description: str, generated_title: str
    ) -> None:
        """Update survey title. Args: survey_description (user's input), generated_title (clean title)."""
        self.ensure_question_asked("update_survey_title")

        title = (generated_title or "").strip()
        if not title:
            from livekit.agents.llm.tool_context import ToolError
            raise ToolError("Title cannot be empty.")
        if len(title) > 100:
            from livekit.agents.llm.tool_context import ToolError
            raise ToolError("Title too long (max 100 chars).")

        logger.info(f"Survey title: '{title}'")
        self.complete_if_ready(title)
