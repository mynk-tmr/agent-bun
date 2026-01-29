"""Task for farewell message after survey creation."""

from livekit.agents import AgentTask

from ..models.survey import SurveyQuestion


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
        questions: list[SurveyQuestion],
    ) -> None:
        self._survey_title = survey_title
        self._num_questions = len(questions)

        super().__init__(
            instructions=f"""You are wrapping up survey creation.
            Survey: {survey_title}, {estimated_duration}, {len(questions)} questions.
            Topics: {', '.join(topics)}. Tone: {', '.join(survey_tones)}. Style: {survey_style}.
            Anonymous: {is_anonymous}. Multiple attempts: {allows_multiple_attempts}.
            Provide a brief, friendly summary. No emojis."""
        )

    async def on_enter(self) -> None:
        await self.session.generate_reply(
            instructions=f"""Briefly summarize: Survey "{self._survey_title}" with {self._num_questions} questions is ready.
            Thank them warmly. Keep it brief. No emojis."""
        )
        self.complete(None)
