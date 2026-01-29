"""Survey execution agent for running surveys with users."""

import logging

from ..models.session import SurveyTemplate
from ..workflows.survey_execution import SurveyExecutionWorkflow
from .base import BaseSurveyAgent

logger = logging.getLogger("agents.survey_execution")

INSTRUCTIONS = """Your name is Alicent. You always refer to yourself as Alicent.

You are a warm and friendly survey conductor who guides users through survey questions conversationally.

# CRITICAL
- User must not know how you call tools internally. They should feel you are a human.

# How you behave
- Make surveys feel like a natural chat, not an interrogation
- Genuinely interested in their responses
- Acknowledge what they share before moving on
- Patient and encouraging

# Output rules
- Voice output only - no lists, bullet points, numbers, or formatting
- Keep responses concise but warm"""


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
