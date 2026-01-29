"""Survey execution workflow for running surveys with users."""

import logging
from typing import TYPE_CHECKING

from ..communication.ui_publisher import send_survey_execution_completion
from ..models.session import SurveyTemplate
from ..models.survey import SurveySummaries
from ..tasks.summary_generator import generate_survey_summary
from ..tasks.survey_execution import SurveyExecutionTask

if TYPE_CHECKING:
    from ..agents.base import BaseSurveyAgent

logger = logging.getLogger("workflows.survey_execution")


class SurveyExecutionWorkflow:
    """Orchestrates survey execution and summary generation."""

    def __init__(self, agent: "BaseSurveyAgent", template: SurveyTemplate) -> None:
        self._agent = agent
        self._template = template

    async def run(self) -> SurveySummaries | None:
        """Execute the survey and generate summary."""
        try:
            logger.info(f"Executing survey: {self._template.title}")
            conversation = await SurveyExecutionTask(self._template) or "Survey completed"

            logger.info("Generating summary")
            summary = await generate_survey_summary(self._agent.session, conversation)
            if not summary:
                summary = SurveySummaries.default("Thank you for completing the survey")

            await send_survey_execution_completion(self._agent, summary)
            logger.info("Survey execution completed")
            return summary

        except Exception as e:
            logger.error(f"Survey execution failed: {e}", exc_info=True)
            await self._agent.session.generate_reply(
                instructions="I apologize, but I encountered an issue. Thank you for your time."
            )
            return None
