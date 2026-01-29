"""Task for collecting survey style from user."""

import logging

from livekit.agents import RunContext
from livekit.agents.llm import function_tool

from .base_collection import BaseCollectionTask

logger = logging.getLogger("tasks.collect_style")

VALID_STYLES = ["pulse", "interview"]


class CollectStyleTask(BaseCollectionTask[str]):
    """Task for collecting desired survey style from user."""

    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        self._survey_title = survey_title
        super().__init__(
            instructions=f"""Collect style for "{survey_title}".
            Options: pulse (quick, focused) or interview (in-depth, detailed).""",
            is_retry=is_retry,
        )

    def get_initial_prompt(self) -> str:
        return f'Ask style for "{self._survey_title}": quick pulse-check or in-depth interview?'

    def get_retry_prompt(self) -> str:
        return f'Style unclear for "{self._survey_title}". Quick pulse-check or in-depth interview?'

    @function_tool
    async def update_survey_style(
        self, ctx: RunContext, user_response: str, style: str
    ) -> None:
        """Update style. Args: user_response, style (pulse or interview)."""
        self.ensure_question_asked("update_survey_style")

        s = (style or "").strip().lower()
        if not s:
            from livekit.agents.llm.tool_context import ToolError
            raise ToolError("Style cannot be empty.")

        # Map to valid styles
        if any(k in s for k in ["pulse", "quick", "short"]):
            s = "pulse"
        elif any(k in s for k in ["interview", "depth", "detailed"]):
            s = "interview"
        else:
            s = "pulse"  # Default

        logger.info(f"Survey style: '{s}'")
        self.complete_if_ready(s)
