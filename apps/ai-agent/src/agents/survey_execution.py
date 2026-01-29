"""Survey execution agent for running surveys with users."""

import logging

from ..models.session import SurveyTemplate
from ..workflows.survey_execution import SurveyExecutionWorkflow
from .base import BaseSurveyAgent

logger = logging.getLogger("agents.survey_execution")

EXECUTION_INSTRUCTIONS = """You are a professional survey conductor.
You guide users through survey questions in a friendly and engaging manner.
Your responses are clear, concise, and without any complex formatting or punctuation including emojis, asterisks, or other symbols.
You maintain a conversational tone while ensuring all questions are answered thoroughly."""


class SurveyExecutionAgent(BaseSurveyAgent):
    """Agent for executing surveys with users."""

    def __init__(self, template: SurveyTemplate) -> None:
        """Initialize survey execution agent.

        Args:
            template: Survey template containing questions and metadata
        """
        super().__init__(instructions=EXECUTION_INSTRUCTIONS)
        self._template = template

    @property
    def template(self) -> SurveyTemplate:
        """Get the survey template."""
        return self._template

    async def on_enter(self) -> None:
        """Called when agent enters the session. Starts survey execution workflow."""
        logger.info(
            f"SurveyExecutionAgent on_enter - executing survey: {self._template.title}"
        )
        try:
            workflow = SurveyExecutionWorkflow(self, self._template)
            result = await workflow.run()
            if result:
                logger.info("Survey execution completed with summary")
            else:
                logger.warning("Survey execution workflow returned None")
        except Exception as e:
            logger.error(f"Error in survey execution workflow: {e}", exc_info=True)
            await self.session.generate_reply(
                instructions="I apologize, but I encountered an issue with the survey. Please try again later."
            )
