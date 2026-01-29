"""Task for collecting survey duration from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collect_duration")

VALID_DURATIONS = [
    "1-2 minutes",
    "3-5 minutes",
    "5-10 minutes",
    "10-15 minutes",
    "15-30 minutes",
    "30+ minutes",
]


class CollectDurationTask(AgentTask[str]):
    """Task for collecting expected survey duration from user."""

    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        """Initialize duration collection task.

        Args:
            survey_title: The survey title for context
            is_retry: Whether this is a retry attempt
        """
        self._survey_title = survey_title
        self._is_retry = is_retry
        self._question_asked = False
        super().__init__(
            instructions=f"""You are collecting the expected duration for a survey titled "{survey_title}".
            Ask how long the user expects the survey to take.
            Valid options are: {', '.join(VALID_DURATIONS)}.
            Map user's response to one of these standard durations.
            ONLY call update_survey_duration after user provides a response.
            Do NOT call update_survey_duration directly without user input."""
        )

    async def on_enter(self) -> None:
        """Ask the user about expected survey duration."""
        if self._is_retry:
            await self.session.generate_reply(
                instructions=f"""The duration wasn't clear.
                Ask again how long they expect the "{self._survey_title}" survey to take.
                Mention the options: 1-2 minutes, 3-5 minutes, 5-10 minutes, 10-15 minutes, 15-30 minutes, or 30+ minutes.
                ONLY call update_survey_duration after user responds.
                Do NOT call update_survey_duration directly."""
            )
        else:
            await self.session.generate_reply(
                instructions=f"""Ask how long they expect the "{self._survey_title}" survey to take.
                Briefly mention options range from 1-2 minutes to 30+ minutes.
                ONLY call update_survey_duration after user responds.
                Do NOT call update_survey_duration directly."""
            )
        self._question_asked = True

    @function_tool
    async def update_survey_duration(
        self, ctx: RunContext, user_response: str, estimated_duration: str
    ) -> None:
        """Update the survey duration based on user's response.

        Args:
            user_response: What the user said about the duration
            estimated_duration: Standardized duration (one of the valid options)
        """
        if not self._question_asked:
            raise ToolError(
                "Question must be asked before calling update_survey_duration."
            )

        estimated_duration = estimated_duration or ""

        if not estimated_duration.strip():
            raise ToolError("Duration cannot be empty.")

        clean_duration = estimated_duration.strip()

        # Try to match to a valid duration
        matched_duration = None
        for valid in VALID_DURATIONS:
            if valid.lower() in clean_duration.lower() or clean_duration.lower() in valid.lower():
                matched_duration = valid
                break

        if not matched_duration:
            # Accept the duration as-is if it looks reasonable
            if any(char.isdigit() for char in clean_duration):
                matched_duration = clean_duration
            else:
                raise ToolError(
                    f"Invalid duration. Please use one of: {', '.join(VALID_DURATIONS)}"
                )

        logger.info(f"Survey duration collected: '{matched_duration}'")

        if not self.done():
            self.complete(matched_duration)
