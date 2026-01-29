"""Task for collecting survey topics from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collect_topics")


class CollectTopicsTask(AgentTask[list[str]]):
    """Task for collecting survey topics/themes from user."""

    def __init__(
        self, survey_title: str, estimated_duration: str, is_retry: bool = False
    ) -> None:
        """Initialize topics collection task.

        Args:
            survey_title: The survey title for context
            estimated_duration: Expected duration for context
            is_retry: Whether this is a retry attempt
        """
        self._survey_title = survey_title
        self._estimated_duration = estimated_duration
        self._is_retry = is_retry
        self._question_asked = False
        super().__init__(
            instructions=f"""You are collecting topics for a "{survey_title}" survey
            that will take {estimated_duration}.
            Ask what main topics or themes the survey should cover.
            Extract a list of clear, distinct topics from user's response.
            ONLY call update_survey_topics after user provides topics.
            Do NOT call update_survey_topics directly without user input."""
        )

    async def on_enter(self) -> None:
        """Ask the user about survey topics."""
        if self._is_retry:
            await self.session.generate_reply(
                instructions=f"""The topics weren't clear.
                Ask again what main topics or themes the "{self._survey_title}" survey should cover.
                Ask for at least 2-3 specific topics.
                ONLY call update_survey_topics after user responds.
                Do NOT call update_survey_topics directly."""
            )
        else:
            await self.session.generate_reply(
                instructions=f"""Ask what main topics or themes the "{self._survey_title}" survey should cover.
                Encourage them to think about 2-5 key areas they want to explore.
                ONLY call update_survey_topics after user responds.
                Do NOT call update_survey_topics directly."""
            )
        self._question_asked = True

    @function_tool
    async def update_survey_topics(
        self, ctx: RunContext, user_response: str, topics: list[str]
    ) -> None:
        """Update the survey topics based on user's response.

        Args:
            user_response: What the user said about topics
            topics: List of extracted topics
        """
        if not self._question_asked:
            raise ToolError(
                "Question must be asked before calling update_survey_topics."
            )

        topics = topics or []

        if not topics:
            raise ToolError(
                "Topics list cannot be empty. Please extract at least one topic."
            )

        # Clean topics
        clean_topics = [t.strip() for t in topics if t and t.strip()]

        if not clean_topics:
            raise ToolError("No valid topics found. Please try again.")

        if len(clean_topics) > 10:
            clean_topics = clean_topics[:10]  # Limit to 10 topics

        logger.info(f"Survey topics collected: {clean_topics}")

        if not self.done():
            self.complete(clean_topics)
