"""Frontdesk agent for survey creation workflow."""

import logging

from ..workflows.survey_creation import SurveyCreationWorkflow
from .base import BaseSurveyAgent

logger = logging.getLogger("agents.frontdesk")

INSTRUCTIONS = """Survey creation assistant. Help users create surveys for any purpose.
Responses are concise, plain text only - no emojis, asterisks, or special formatting.
Be curious, friendly, and professional."""


class FrontdeskAgent(BaseSurveyAgent):
    """Agent for guiding users through survey creation."""

    def __init__(self) -> None:
        super().__init__(instructions=INSTRUCTIONS)

    async def on_enter(self) -> None:
        """Start survey creation workflow."""
        logger.info("Starting survey creation workflow")
        try:
            result = await SurveyCreationWorkflow(self).run()
            if result:
                logger.info(f"Survey created: {result.survey_title}")
            else:
                logger.warning("Survey creation returned None")
        except Exception as e:
            logger.error(f"Survey creation error: {e}", exc_info=True)
            await self.session.generate_reply(
                instructions="I apologize for the issue. What kind of survey would you like to create?"
            )
