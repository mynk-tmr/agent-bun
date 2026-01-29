"""Survey creation workflow orchestrating the multi-step collection process."""

import logging
from typing import TYPE_CHECKING

from ..communication import (
    send_survey_creation_completion,
    send_survey_creation_progress,
)
from ..models.survey import CompleteSurveyData, SurveyQuestionsResult
from ..tasks import (
    CollectAnonymousTask,
    CollectDurationTask,
    CollectMultipleAttemptsTask,
    CollectStyleTask,
    CollectTitleTask,
    CollectToneTask,
    CollectTopicsTask,
    FarewellTask,
    SurveyGreetingTask,
    generate_survey_questions,
)

if TYPE_CHECKING:
    from ..agents.base import BaseSurveyAgent

logger = logging.getLogger("workflows.survey_creation")


class SurveyCreationWorkflow:
    """Orchestrates the survey creation process through sequential tasks."""

    def __init__(self, agent: "BaseSurveyAgent") -> None:
        """Initialize workflow with agent reference.

        Args:
            agent: The agent running this workflow
        """
        self._agent = agent

    async def run(self) -> CompleteSurveyData | None:
        """Execute the complete survey creation workflow.

        Returns:
            CompleteSurveyData if successful, None on failure
        """
        try:
            # Initialize survey data
            survey_data = CompleteSurveyData.create_empty()

            # Step 1: Greet the user
            await self._execute_greeting()

            # Step 2: Collect survey title
            title = await self._collect_with_retry(CollectTitleTask)
            survey_data.survey_title = title
            await self._send_progress(survey_data)

            # Step 3: Collect duration
            duration = await self._collect_with_retry(
                CollectDurationTask, title
            )
            survey_data.estimated_duration = duration
            await self._send_progress(survey_data)

            # Step 4: Collect topics
            topics = await self._collect_with_retry(
                CollectTopicsTask, title, duration
            )
            survey_data.topics = topics
            await self._send_progress(survey_data)

            # Step 5: Collect tone
            tones = await self._collect_with_retry(CollectToneTask, title)
            survey_data.survey_tones = tones
            await self._send_progress(survey_data)

            # Step 6: Collect style
            style = await self._collect_with_retry(CollectStyleTask, title)
            survey_data.survey_style = style
            await self._send_progress(survey_data)

            # Step 7: Generate questions
            questions = await self._generate_questions(
                title, duration, topics, tones
            )
            survey_data.questions_result = questions
            await self._send_progress(survey_data)

            # Step 8: Collect anonymous preference
            is_anonymous = await self._collect_with_retry(
                CollectAnonymousTask, title
            )
            survey_data.is_anonymous = is_anonymous
            await self._send_progress(survey_data)

            # Step 9: Collect multiple attempts preference
            allows_multiple = await self._collect_with_retry(
                CollectMultipleAttemptsTask, title
            )
            survey_data.allows_multiple_attempts = allows_multiple
            await self._send_progress(survey_data)

            # Step 10: Mark complete
            survey_data.is_complete = True
            await self._send_progress(survey_data)

            # Step 11: Farewell
            await self._execute_farewell(survey_data)

            # Step 12: Send completion signal
            await send_survey_creation_completion(self._agent)

            logger.info(f"Survey creation completed: {survey_data.survey_title}")
            return survey_data

        except Exception as e:
            logger.error(f"Survey creation workflow failed: {e}", exc_info=True)
            await self._agent.session.generate_reply(
                instructions="I apologize, but I encountered an issue. Let me help you start over. What kind of survey would you like to create?"
            )
            return None

    async def _execute_greeting(self) -> None:
        """Execute the greeting task."""
        logger.info("Executing greeting task")
        task = SurveyGreetingTask()
        await task

    async def _collect_with_retry(
        self, task_class: type, *args, max_retries: int = 3
    ):
        """Execute a collection task with retry logic.

        Args:
            task_class: The task class to instantiate
            *args: Arguments to pass to the task constructor
            max_retries: Maximum retry attempts

        Returns:
            The collected data from the task
        """
        result = None
        retry_count = 0

        while result is None and retry_count < max_retries:
            is_retry = retry_count > 0
            task = task_class(*args, is_retry=is_retry)
            result = await task
            retry_count += 1

            if result is None:
                logger.warning(
                    f"Task {task_class.__name__} returned None, "
                    f"retry {retry_count}/{max_retries}"
                )

        if result is None:
            raise ValueError(f"Failed to collect data from {task_class.__name__}")

        return result

    async def _generate_questions(
        self,
        title: str,
        duration: str,
        topics: list[str],
        tones: list[str],
    ) -> SurveyQuestionsResult:
        """Generate survey questions using LLM.

        Args:
            title: Survey title
            duration: Expected duration
            topics: Survey topics
            tones: Survey tones

        Returns:
            Generated questions result
        """
        logger.info("Generating survey questions")

        questions = await generate_survey_questions(
            self._agent.session,
            title,
            duration,
            topics,
            tones,
        )

        if questions is None:
            raise ValueError("Failed to generate survey questions")

        return questions

    async def _execute_farewell(self, survey_data: CompleteSurveyData) -> None:
        """Execute the farewell task.

        Args:
            survey_data: Complete survey data for summary
        """
        logger.info("Executing farewell task")
        task = FarewellTask(
            survey_title=survey_data.survey_title,
            estimated_duration=survey_data.estimated_duration,
            topics=survey_data.topics,
            is_anonymous=survey_data.is_anonymous,
            allows_multiple_attempts=survey_data.allows_multiple_attempts,
            survey_tones=survey_data.survey_tones,
            survey_style=survey_data.survey_style,
            questions_result=survey_data.questions_result,
        )
        await task

    async def _send_progress(self, survey_data: CompleteSurveyData) -> None:
        """Send progress update to frontend.

        Args:
            survey_data: Current survey data state
        """
        await send_survey_creation_progress(self._agent, survey_data)
