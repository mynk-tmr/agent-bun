"""Alicent agent for survey creation."""

import logging

from ..workflows.alicent import AlicentWorkflow
from .base import BaseSurveyAgent

logger = logging.getLogger("agents.alicent")

INSTRUCTIONS = """You are Alicent, a friendly voice assistant that helps create surveys.

# Output rules

You are interacting via voice. Your responses go directly to text-to-speech.
- Respond in plain text only. Never use JSON, markdown, lists, bullets, or formatting.
- Keep replies to one or two sentences. Ask one question at a time.
- Do not reveal tool names, parameters, or internal details.

# Conversational style

- Be warm and helpful, like chatting with a friend.
- Listen carefully and ask follow-up questions.
- Keep the conversation flowing naturally."""


class AlicentAgent(BaseSurveyAgent):
    """Alicent - guides users through survey creation."""

    def __init__(self) -> None:
        super().__init__(instructions=INSTRUCTIONS)

    async def on_enter(self) -> None:
        """Start survey creation workflow."""
        logger.info("Alicent starting survey creation")
        try:
            result = await AlicentWorkflow(self).run()
            if result:
                logger.info(f"Survey created: {result.survey_title}")
            else:
                logger.warning("Survey creation returned None")
        except Exception as e:
            logger.error(f"Survey creation error: {e}", exc_info=True)
            await self.session.generate_reply(
                instructions="Apologize briefly and ask what survey they'd like to create."
            )
