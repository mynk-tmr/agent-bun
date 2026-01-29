"""Task for collecting anonymous preference from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collect_anonymous")


class CollectAnonymousTask(AgentTask[bool]):
    """Task for collecting whether survey responses should be anonymous."""

    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        """Initialize anonymous preference task.

        Args:
            survey_title: The survey title for context
            is_retry: Whether this is a retry attempt
        """
        self._survey_title = survey_title
        self._is_retry = is_retry
        self._question_asked = False
        super().__init__(
            instructions=f"""You are collecting the anonymity preference for a "{survey_title}" survey.
            Ask if responses should be anonymous or if respondent identity should be tracked.
            ONLY call update_anonymous_preference after user provides a response.
            Do NOT call update_anonymous_preference directly without user input."""
        )

    async def on_enter(self) -> None:
        """Ask the user about anonymity preference."""
        if self._is_retry:
            await self.session.generate_reply(
                instructions=f"""The anonymity preference wasn't clear.
                Ask again: should the "{self._survey_title}" survey responses be anonymous?
                A simple yes or no is fine.
                ONLY call update_anonymous_preference after user responds.
                Do NOT call update_anonymous_preference directly."""
            )
        else:
            await self.session.generate_reply(
                instructions=f"""Ask if the "{self._survey_title}" survey should collect responses anonymously.
                Explain briefly that anonymous surveys can encourage more honest feedback.
                ONLY call update_anonymous_preference after user responds.
                Do NOT call update_anonymous_preference directly."""
            )
        self._question_asked = True

    @function_tool
    async def update_anonymous_preference(
        self, ctx: RunContext, user_response: str, is_anonymous: bool
    ) -> None:
        """Update the anonymous preference based on user's response.

        Args:
            user_response: What the user said about anonymity
            is_anonymous: True if responses should be anonymous
        """
        if not self._question_asked:
            raise ToolError(
                "Question must be asked before calling update_anonymous_preference."
            )

        logger.info(f"Anonymous preference collected: {is_anonymous}")

        if not self.done():
            self.complete(is_anonymous)
