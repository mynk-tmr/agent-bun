"""Survey creation workflow orchestrating the multi-step collection process."""

import logging
from typing import TYPE_CHECKING

from ..communication.ui_publisher import (
    send_survey_creation_completion,
    send_survey_creation_progress,
)
from ..models.survey import CompleteSurveyData
from ..tasks.collect_anonymous import CollectAnonymousTask
from ..tasks.collect_duration import CollectDurationTask
from ..tasks.collect_multiple import CollectMultipleAttemptsTask
from ..tasks.collect_style import CollectStyleTask
from ..tasks.collect_title import CollectTitleTask
from ..tasks.collect_tone import CollectToneTask
from ..tasks.collect_topics import CollectTopicsTask
from ..tasks.farewell import FarewellTask
from ..tasks.generate_questions import generate_survey_questions
from ..tasks.greeting import SurveyGreetingTask

if TYPE_CHECKING:
    from ..agents.base import BaseSurveyAgent

logger = logging.getLogger("workflows.survey_creation")


class SurveyCreationWorkflow:
    """Orchestrates the survey creation process through sequential tasks."""

    def __init__(self, agent: "BaseSurveyAgent") -> None:
        self._agent = agent

    async def run(self) -> CompleteSurveyData | None:
        try:
            data = CompleteSurveyData()

            await SurveyGreetingTask()

            data.survey_title = await self._collect(CollectTitleTask)
            await self._send_progress(data)

            data.estimated_duration = await self._collect(CollectDurationTask, data.survey_title)
            await self._send_progress(data)

            data.topics = await self._collect(CollectTopicsTask, data.survey_title, data.estimated_duration)
            await self._send_progress(data)

            data.survey_tones = await self._collect(CollectToneTask, data.survey_title)
            await self._send_progress(data)

            data.survey_style = await self._collect(CollectStyleTask, data.survey_title)
            await self._send_progress(data)

            result = await generate_survey_questions(
                self._agent.session, data.survey_title, data.estimated_duration, data.topics, data.survey_tones
            )
            if not result:
                raise ValueError("Failed to generate questions")
            data.questions, data.first_question_id = result
            await self._send_progress(data)

            data.is_anonymous = await self._collect(CollectAnonymousTask, data.survey_title)
            await self._send_progress(data)

            data.allows_multiple_attempts = await self._collect(CollectMultipleAttemptsTask, data.survey_title)
            await self._send_progress(data)

            data.is_complete = True
            await self._send_progress(data)

            await FarewellTask(
                data.survey_title,
                data.estimated_duration,
                data.topics,
                data.is_anonymous,
                data.allows_multiple_attempts,
                data.survey_tones,
                data.survey_style,
                data.questions,
            )

            await send_survey_creation_completion(self._agent)
            return data

        except Exception as e:
            logger.error(f"Survey creation failed: {e}", exc_info=True)
            await self._agent.session.generate_reply(
                instructions="I apologize, I encountered an issue. What kind of survey would you like to create?"
            )
            return None

    async def _collect(self, task_class: type, *args, max_retries: int = 3):
        for i in range(max_retries):
            result = await task_class(*args, is_retry=i > 0)
            if result is not None:
                return result
        raise ValueError(f"Failed to collect from {task_class.__name__}")

    async def _send_progress(self, data: CompleteSurveyData) -> None:
        await send_survey_creation_progress(self._agent, data)
