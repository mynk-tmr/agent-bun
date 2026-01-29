"""Lifecycle tasks for survey start and end."""

from livekit.agents import AgentTask


class SurveyGreetingTask(AgentTask[None]):
    def __init__(self) -> None:
        super().__init__(instructions="Survey creation assistant greeting.")

    async def on_enter(self) -> None:
        await self.session.generate_reply(
            instructions="Greet user briefly as survey creation assistant. No emojis."
        )
        self.complete(None)


class FarewellTask(AgentTask[None]):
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
