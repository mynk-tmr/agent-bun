"""Greeting task for survey creation workflow."""

from livekit.agents import AgentTask


class SurveyGreetingTask(AgentTask[None]):
    def __init__(self) -> None:
        super().__init__(instructions="Survey creation assistant greeting.")

    async def on_enter(self) -> None:
        await self.session.generate_reply(
            instructions="Greet user briefly as survey creation assistant. No emojis."
        )
        self.complete(None)
