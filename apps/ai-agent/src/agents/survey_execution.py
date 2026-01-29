"""Survey execution agent for running surveys with users."""

import logging

from ..models.session import SurveyTemplate
from ..workflows.survey_execution import SurveyExecutionWorkflow
from .base import BaseSurveyAgent

logger = logging.getLogger("agents.survey_execution")

INSTRUCTIONS = """Survey conductor. Guide users through questions conversationally.
Responses are clear, concise, plain text only - no emojis, asterisks, or special formatting.
Ensure thorough responses while maintaining a friendly tone."""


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
