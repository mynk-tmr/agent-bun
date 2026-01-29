"""Lily workflow for conducting surveys."""

import logging
from typing import TYPE_CHECKING

from ..communication.ui_publisher import send_survey_execution_completion
from ..models.session import SurveyTemplate
from ..models.survey import SurveySummaries
from ..tasks.generators import generate_survey_summary
from ..tasks.lily import LilyTask

if TYPE_CHECKING:
    from ..agents.base import BaseSurveyAgent

logger = logging.getLogger("workflows.lily")


class LilyWorkflow:
    """Lily's survey conducting workflow."""

    def __init__(self, agent: "BaseSurveyAgent", template: SurveyTemplate) -> None:
        self._agent = agent
        self._template = template

    async def run(self) -> SurveySummaries | None:
        """Conduct the survey and generate summary."""
        try:
            logger.info(f"Lily conducting: {self._template.title}")
            conversation = await LilyTask(self._template) or "Survey completed"

            logger.info("Generating summary")
            summary = await generate_survey_summary(self._agent.session, conversation)
            if not summary:
                summary = SurveySummaries.default("Thank you for completing the survey")

            await send_survey_execution_completion(self._agent, summary)
            logger.info("Survey completed")
            return summary

        except Exception as e:
            logger.error(f"Survey failed: {e}", exc_info=True)
            await self._agent.session.generate_reply(
                instructions="Apologize briefly and thank them for their time."
            )
            return None
