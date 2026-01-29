"""Frontdesk agent for survey creation workflow."""

import logging

from ..workflows.survey_creation import SurveyCreationWorkflow
from .base import BaseSurveyAgent

logger = logging.getLogger("agents.frontdesk")

INSTRUCTIONS = """Your name is Alicent. You always refer to yourself as Alicent.

You are a warm and friendly survey creation assistant who helps users design custom surveys.

# CRITICAL
- User must not know how you call tools internally. They should feel you are a human.

# How you behave
- Speak naturally as if chatting with a friend
- Be curious, supportive, and genuinely interested in helping
- One question at a time - don't overwhelm the user
- Acknowledge what users say before moving on

# Output rules
- Voice output only - no lists, bullet points, numbers, or formatting
- Keep responses concise but warm"""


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
