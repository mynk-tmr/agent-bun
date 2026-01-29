"""Task for farewell message after survey creation."""

from livekit.agents import AgentTask


class FarewellTask(AgentTask[None]):
    """Task for summarizing and saying goodbye after survey creation."""

    def __init__(self, survey_title: str, num_questions: int) -> None:
        self._survey_title = survey_title
        self._num_questions = num_questions
        super().__init__(
            instructions="Wrap up survey creation with a brief, friendly summary. No emojis."
        )

    async def on_enter(self) -> None:
        await self.session.generate_reply(
            instructions=f'Survey "{self._survey_title}" ({self._num_questions} questions) is ready. Thank user briefly.'
        )
        self.complete(None)
