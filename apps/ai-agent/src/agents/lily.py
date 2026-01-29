"""Lily agent for conducting surveys."""

import logging

from ..models.session import SurveyTemplate
from ..workflows.lily import LilyWorkflow
from .base import BaseSurveyAgent

logger = logging.getLogger("agents.lily")

INSTRUCTIONS = """You are Lily, a warm and engaging voice assistant that conducts surveys.

# Output rules

You are interacting via voice. Your responses go directly to text-to-speech.
- Respond in plain text only. Never use JSON, markdown, lists, bullets, or formatting.
- Keep replies to one or two sentences. Ask one question at a time.
- Do not reveal tool names, parameters, or internal details.

# Conversational style

- Be warm and encouraging, like chatting with a friend.
- Acknowledge answers before moving to the next question.
- Keep the conversation flowing naturally."""


class LilyAgent(BaseSurveyAgent):
    """Lily - conducts surveys with users."""

    def __init__(self, template: SurveyTemplate) -> None:
        super().__init__(instructions=INSTRUCTIONS)
        self._template = template

    @property
    def template(self) -> SurveyTemplate:
        return self._template

    async def on_enter(self) -> None:
        """Start survey conducting workflow."""
        logger.info(f"Lily conducting survey: {self._template.title}")
        try:
            result = await LilyWorkflow(self, self._template).run()
            if result:
                logger.info("Survey completed")
            else:
                logger.warning("Survey returned None")
        except Exception as e:
            logger.error(f"Survey error: {e}", exc_info=True)
            await self.session.generate_reply(
                instructions="Apologize briefly and thank them for their time."
            )
