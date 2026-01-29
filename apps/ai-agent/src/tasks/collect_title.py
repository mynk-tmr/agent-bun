"""Task for collecting survey title from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collect_title")


class CollectTitleTask(AgentTask[str]):
    """Task for collecting and validating survey title from user."""

    def __init__(self, is_retry: bool = False) -> None:
        """Initialize title collection task.

        Args:
            is_retry: Whether this is a retry attempt
        """
        self._is_retry = is_retry
        self._question_asked = False
        super().__init__(
            instructions="""You are collecting a survey title from the user.
            Ask what kind of survey the user wants to create.
            Extract or generate an appropriate title based on user's response.
            Handle input as potentially noisy voice transcription.
            Generate simple, plain text title without formatting, quotes, asterisks, or special characters.
            ONLY call update_survey_title after user provides what kind of survey they want.
            Do NOT call update_survey_title directly without user input.
            After calling update_survey_title successfully, do not generate a response back to user.
            Stay focused on getting the survey title only."""
        )

    async def on_enter(self) -> None:
        """Ask the user what kind of survey they want to create."""
        if self._is_retry:
            await self.session.generate_reply(
                instructions="""The user's response was unclear.
                Politely ask again what type of survey they want to create.
                Give examples like: customer feedback survey, employee satisfaction survey, or market research survey.
                Use plain text only, no quotes, asterisks, or special characters.
                ONLY call update_survey_title after user provides what kind of survey they want.
                Do NOT call update_survey_title directly."""
            )
        else:
            await self.session.generate_reply(
                instructions="""Ask the user what kind of survey they would like to create.
                Be friendly and give a brief example if helpful.
                Use plain text only, no quotes, asterisks, or special characters.
                ONLY call update_survey_title after user provides what kind of survey they want.
                Do NOT call update_survey_title directly."""
            )
        self._question_asked = True

    @function_tool
    async def update_survey_title(
        self, ctx: RunContext, survey_description: str, generated_title: str
    ) -> None:
        """Update the survey title based on user's description.

        Args:
            survey_description: What the user said about the type of survey they want
            generated_title: An appropriate title generated based on user's description
        """
        if not self._question_asked:
            raise ToolError(
                "Question must be asked before calling update_survey_title. "
                "Please ask the user what kind of survey they want to create first."
            )

        survey_description = survey_description or ""
        generated_title = generated_title or ""

        if not generated_title.strip():
            raise ToolError(
                "Survey title cannot be empty. "
                "Please provide a valid survey title in the generated_title parameter."
            )

        clean_title = generated_title.strip()
        if len(clean_title) > 100:
            raise ToolError(
                "Survey title is too long (over 100 characters). "
                "Please provide a shorter title."
            )

        logger.info(f"Survey title collected: '{clean_title}' from: '{survey_description}'")

        if not self.done():
            self.complete(clean_title)
