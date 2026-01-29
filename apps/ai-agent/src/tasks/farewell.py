"""Task for farewell message after survey creation."""

import logging

from livekit.agents import AgentTask

from ..models.survey import SurveyQuestionsResult

logger = logging.getLogger("tasks.farewell")


class FarewellTask(AgentTask[None]):
    """Task for summarizing and saying goodbye after survey creation."""

    def __init__(
        self,
        survey_title: str,
        estimated_duration: str,
        topics: list[str],
        is_anonymous: bool,
        allows_multiple_attempts: bool,
        survey_tones: list[str],
        survey_style: str,
        questions_result: SurveyQuestionsResult | None,
    ) -> None:
        """Initialize farewell task with survey summary data.

        Args:
            survey_title: The survey title
            estimated_duration: Expected duration
            topics: Survey topics
            is_anonymous: Whether survey is anonymous
            allows_multiple_attempts: Whether multiple attempts allowed
            survey_tones: Survey tones
            survey_style: Survey style
            questions_result: Generated questions
        """
        self._survey_title = survey_title
        self._estimated_duration = estimated_duration
        self._topics = topics
        self._is_anonymous = is_anonymous
        self._allows_multiple_attempts = allows_multiple_attempts
        self._survey_tones = survey_tones
        self._survey_style = survey_style
        self._questions_result = questions_result

        num_questions = (
            len(questions_result.questions) if questions_result else 0
        )

        super().__init__(
            instructions=f"""You are wrapping up survey creation.
            Survey details:
            - Title: {survey_title}
            - Duration: {estimated_duration}
            - Topics: {', '.join(topics)}
            - Tone: {', '.join(survey_tones)}
            - Style: {survey_style}
            - Anonymous: {is_anonymous}
            - Multiple attempts: {allows_multiple_attempts}
            - Questions generated: {num_questions}

            Provide a brief, friendly summary and thank them for creating the survey.
            Do not use emojis or special formatting."""
        )

    async def on_enter(self) -> None:
        """Deliver farewell message."""
        num_questions = (
            len(self._questions_result.questions) if self._questions_result else 0
        )

        logger.info(f"Delivering farewell for survey: {self._survey_title}")

        await self.session.generate_reply(
            instructions=f"""Summarize what was created:
            - Survey titled "{self._survey_title}"
            - Takes about {self._estimated_duration}
            - Covers: {', '.join(self._topics)}
            - {num_questions} questions generated
            - Style: {self._survey_style}
            - {'Anonymous responses' if self._is_anonymous else 'Tracked responses'}
            - {'Multiple attempts allowed' if self._allows_multiple_attempts else 'Single attempt only'}

            Thank them warmly and let them know the survey is ready.
            Keep it brief and friendly.
            Do not use emojis or special formatting."""
        )

        self.complete(None)
