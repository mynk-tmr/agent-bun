"""Task for collecting survey style from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collect_style")

VALID_STYLES = ["pulse", "interview"]


class CollectStyleTask(AgentTask[str]):
    """Task for collecting desired survey style from user."""

    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        """Initialize style collection task.

        Args:
            survey_title: The survey title for context
            is_retry: Whether this is a retry attempt
        """
        self._survey_title = survey_title
        self._is_retry = is_retry
        self._question_asked = False
        super().__init__(
            instructions=f"""You are collecting the style for a "{survey_title}" survey.
            There are two styles:
            - "pulse": Quick check-in style with shorter, focused questions
            - "interview": In-depth conversation style with more detailed questions
            ONLY call update_survey_style after user provides a response.
            Do NOT call update_survey_style directly without user input."""
        )

    async def on_enter(self) -> None:
        """Ask the user about survey style."""
        if self._is_retry:
            await self.session.generate_reply(
                instructions=f"""The style preference wasn't clear.
                Ask again: should the "{self._survey_title}" survey be a quick pulse-check
                or a more in-depth interview style?
                ONLY call update_survey_style after user responds.
                Do NOT call update_survey_style directly."""
            )
        else:
            await self.session.generate_reply(
                instructions=f"""Ask about the survey style for "{self._survey_title}".
                Would they prefer a quick pulse-check style with focused questions,
                or an in-depth interview style with more detailed questions?
                ONLY call update_survey_style after user responds.
                Do NOT call update_survey_style directly."""
            )
        self._question_asked = True

    @function_tool
    async def update_survey_style(
        self, ctx: RunContext, user_response: str, style: str
    ) -> None:
        """Update the survey style based on user's response.

        Args:
            user_response: What the user said about style
            style: Either "pulse" or "interview"
        """
        if not self._question_asked:
            raise ToolError(
                "Question must be asked before calling update_survey_style."
            )

        style = style or ""
        clean_style = style.strip().lower()

        if not clean_style:
            raise ToolError("Style cannot be empty.")

        # Map to valid styles
        if "pulse" in clean_style or "quick" in clean_style or "short" in clean_style:
            clean_style = "pulse"
        elif "interview" in clean_style or "depth" in clean_style or "detailed" in clean_style:
            clean_style = "interview"
        elif clean_style not in VALID_STYLES:
            # Default to pulse if unclear
            clean_style = "pulse"

        logger.info(f"Survey style collected: '{clean_style}'")

        if not self.done():
            self.complete(clean_style)
