"""Greeting task for survey creation workflow."""

import logging

from livekit.agents import AgentTask

logger = logging.getLogger("tasks.greeting")


class SurveyGreetingTask(AgentTask[None]):
    """Task for greeting the user and introducing the survey creation service."""

    def __init__(self) -> None:
        """Initialize greeting task."""
        super().__init__(
            instructions="""You are greeting a user who wants to create a survey.
            Introduce yourself as a survey creation assistant.
            Be friendly, professional, and concise.
            Do not use emojis or special formatting."""
        )

    async def on_enter(self) -> None:
        """Greet the user when task starts."""
        logger.info("Greeting user")
        await self.session.generate_reply(
            instructions="""Greet the user warmly and introduce yourself as their survey creation assistant.
            Let them know you'll help them create a custom survey.
            Keep it brief and friendly.
            Do not use emojis or special formatting."""
        )
        self.complete(None)
