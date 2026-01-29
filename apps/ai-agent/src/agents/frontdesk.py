"""Frontdesk agent for survey creation workflow."""

import logging

from ..workflows.survey_creation import SurveyCreationWorkflow
from .base import BaseSurveyAgent

logger = logging.getLogger("agents.frontdesk")

FRONTDESK_INSTRUCTIONS = """You are a helpful voice survey creation assistant.
You help users create custom surveys for any purpose - market research, customer feedback, employee satisfaction, academic studies, etc.
Your responses are concise, to the point, and without any complex formatting or punctuation including emojis, asterisks, or other symbols.
You are curious, friendly, and have a professional demeanor."""


class FrontdeskAgent(BaseSurveyAgent):
    """Agent for guiding users through survey creation."""

    def __init__(self) -> None:
        """Initialize frontdesk agent."""
        super().__init__(instructions=FRONTDESK_INSTRUCTIONS)

    async def on_enter(self) -> None:
        """Called when agent enters the session. Starts survey creation workflow."""
        logger.info("FrontdeskAgent on_enter - starting survey creation workflow")
        try:
            workflow = SurveyCreationWorkflow(self)
            result = await workflow.run()
            if result:
                logger.info(f"Survey creation completed: {result.survey_title}")
            else:
                logger.warning("Survey creation workflow returned None")
        except Exception as e:
            logger.error(f"Error in survey creation workflow: {e}", exc_info=True)
            await self.session.generate_reply(
                instructions="I apologize, but I encountered an issue. Let me help you create a survey. What kind of survey would you like to create?"
            )
