"""Task for collecting multiple attempts preference from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collect_multiple")


class CollectMultipleAttemptsTask(AgentTask[bool]):
    """Task for collecting whether multiple survey attempts should be allowed."""

    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        """Initialize multiple attempts preference task.

        Args:
            survey_title: The survey title for context
            is_retry: Whether this is a retry attempt
        """
        self._survey_title = survey_title
        self._is_retry = is_retry
        self._question_asked = False
        super().__init__(
            instructions=f"""You are collecting whether multiple attempts should be allowed for a "{survey_title}" survey.
            Ask if respondents should be able to take the survey more than once.
            ONLY call update_multiple_attempts after user provides a response.
            Do NOT call update_multiple_attempts directly without user input."""
        )

    async def on_enter(self) -> None:
        """Ask the user about multiple attempts preference."""
        if self._is_retry:
            await self.session.generate_reply(
                instructions=f"""The preference wasn't clear.
                Ask again: should people be able to take the "{self._survey_title}" survey more than once?
                A simple yes or no is fine.
                ONLY call update_multiple_attempts after user responds.
                Do NOT call update_multiple_attempts directly."""
            )
        else:
            await self.session.generate_reply(
                instructions=f"""Ask if people should be allowed to take the "{self._survey_title}" survey multiple times.
                This might be useful for tracking changes over time.
                ONLY call update_multiple_attempts after user responds.
                Do NOT call update_multiple_attempts directly."""
            )
        self._question_asked = True

    @function_tool
    async def update_multiple_attempts(
        self, ctx: RunContext, user_response: str, allows_multiple: bool
    ) -> None:
        """Update the multiple attempts preference based on user's response.

        Args:
            user_response: What the user said about multiple attempts
            allows_multiple: True if multiple attempts should be allowed
        """
        if not self._question_asked:
            raise ToolError(
                "Question must be asked before calling update_multiple_attempts."
            )

        logger.info(f"Multiple attempts preference collected: {allows_multiple}")

        if not self.done():
            self.complete(allows_multiple)
