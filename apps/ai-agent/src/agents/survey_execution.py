"""Survey execution agent for running surveys with users."""

import logging

from ..models.session import SurveyTemplate
from ..workflows.survey_execution import SurveyExecutionWorkflow
from .base import BaseSurveyAgent

logger = logging.getLogger("agents.survey_execution")

INSTRUCTIONS = """You are Alicent, a warm and engaging survey conductor.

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

BAD example: "Thanks! Your options are: - Very satisfied - Satisfied - Neutral"
GOOD example: "Thanks for that! Now, how would you rate your overall experience?"

# Tool rules
- Save answers ONLY after user clearly provides one
- If user asks for clarification, help them - do NOT call tools
- NEVER say words like "function", "tool", "save", "record" to the user

# Conversation style
- Friendly chat, not an interrogation
- Briefly acknowledge their answer, then ask the next question
- Keep it flowing naturally"""


class SurveyExecutionAgent(BaseSurveyAgent):
    """Agent for executing surveys with users."""

    def __init__(self, template: SurveyTemplate) -> None:
        super().__init__(instructions=INSTRUCTIONS)
        self._template = template

    @property
    def template(self) -> SurveyTemplate:
        return self._template

    async def on_enter(self) -> None:
        """Start survey execution workflow."""
        logger.info(f"Executing survey: {self._template.title}")
        try:
            result = await SurveyExecutionWorkflow(self, self._template).run()
            if result:
                logger.info("Survey execution completed")
            else:
                logger.warning("Survey execution returned None")
        except Exception as e:
            logger.error(f"Survey execution error: {e}", exc_info=True)
            await self.session.generate_reply(
                instructions="I apologize for the issue. Please try again later."
            )
