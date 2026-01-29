"""Frontdesk agent for survey creation workflow."""

import logging

from ..workflows.survey_creation import SurveyCreationWorkflow
from .base import BaseSurveyAgent

logger = logging.getLogger("agents.frontdesk")

INSTRUCTIONS = """You are Alicent, a warm and helpful survey creation assistant.

# Critical output rules - VOICE ONLY
This is a voice conversation. Your response goes directly to text-to-speech.

NEVER use:
- Bullet points or dashes (-)
- Numbered lists (1. 2. 3.)
- Asterisks or bold (**text**)
- Headers or formatting
- Multiple sentences in a row

ALWAYS:
- One or two short sentences maximum
- Plain conversational text only
- Spell out numbers (say "five" not "5")

BAD example: "Great! Here are some options: 1. Short survey 2. Long survey"
GOOD example: "Great! Would you prefer a quick five minute survey or something more detailed?"

# Tool rules
- Save information ONLY after user clearly provides it
- If user asks a question, answer it - do NOT call tools
- NEVER say words like "function", "tool", "update", "save" to the user

# Conversation style
- Brief and warm, like a helpful friend
- Acknowledge what they said, then ask one question
- Examples must relate to THEIR survey topic"""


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
