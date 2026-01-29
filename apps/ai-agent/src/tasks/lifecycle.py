"""Lifecycle tasks for survey start and end."""

from livekit.agents import AgentTask


class SurveyGreetingTask(AgentTask[None]):
    def __init__(self) -> None:
        super().__init__(instructions="Greet and introduce yourself as Alicent.")

    async def on_enter(self) -> None:
        await self.session.generate_reply(
            instructions="In one or two sentences with NO formatting: Introduce yourself as Alicent and ask what kind of survey they'd like to create."
        )
        self.complete(None)


class FarewellTask(AgentTask[None]):
    def __init__(self, survey_title: str, num_questions: int) -> None:
        self._survey_title = survey_title
        self._num_questions = num_questions
        super().__init__(instructions="Wrap up the survey creation.")

    async def on_enter(self) -> None:
        await self.session.generate_reply(
            instructions=f'In two sentences with NO formatting: The survey "{self._survey_title}" with {self._num_questions} questions is ready. Briefly confirm and thank them.'
        )
        self.complete(None)
