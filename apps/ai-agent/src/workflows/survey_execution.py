"""Survey execution workflow for running surveys with users."""

import logging
from typing import TYPE_CHECKING

from ..communication import send_survey_execution_completion
from ..models.session import SurveyTemplate
from ..models.survey import SurveySummaries
from ..tasks import SurveyExecutionTask, generate_survey_summary

if TYPE_CHECKING:
    from ..agents.base import BaseSurveyAgent

logger = logging.getLogger("workflows.survey_execution")


class SurveyExecutionWorkflow:
    """Orchestrates survey execution and summary generation."""

    def __init__(self, agent: "BaseSurveyAgent", template: SurveyTemplate) -> None:
        """Initialize workflow with agent and template.

        Args:
            agent: The agent running this workflow
            template: Survey template with questions
        """
        self._agent = agent
        self._template = template

    async def run(self) -> SurveySummaries | None:
        """Execute the survey and generate summary.

        Returns:
            SurveySummaries if successful, None on failure
        """
        try:
            # Step 1: Execute survey
            logger.info(f"Executing survey: {self._template.title}")
            conversation_history = await self._execute_survey()

            # Step 2: Generate summary
            logger.info("Generating survey summary")
            summary = await self._generate_summary(conversation_history)

            # Step 3: Send completion with summary
            await send_survey_execution_completion(self._agent, summary)

            logger.info("Survey execution workflow completed")
            return summary

        except Exception as e:
            logger.error(f"Survey execution workflow failed: {e}", exc_info=True)
            await self._agent.session.generate_reply(
                instructions="I apologize, but I encountered an issue with the survey. Thank you for your time."
            )
            return None

    async def _execute_survey(self) -> str:
        """Execute the survey and collect conversation history.

        Returns:
            Conversation history as formatted text
        """
        task = SurveyExecutionTask(self._template)
        conversation_history = await task

        if not conversation_history:
            conversation_history = "Survey completed but no history recorded"

        return conversation_history

    async def _generate_summary(self, conversation_history: str) -> SurveySummaries:
        """Generate summary from conversation history.

        Args:
            conversation_history: Formatted conversation text

        Returns:
            Generated summaries
        """
        summary = await generate_survey_summary(
            self._agent.session,
            conversation_history,
        )

        if summary is None:
            # Return default summary on failure
            from ..models.survey import Summary

            summary = SurveySummaries(
                results=[
                    Summary(
                        head="Survey Completed",
                        details=["Thank you for completing the survey"],
                    )
                ]
            )

        return summary
