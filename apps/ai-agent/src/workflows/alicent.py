"""Alicent workflow for survey creation."""

import logging
from typing import TYPE_CHECKING

from ..models.survey import CompleteSurveyData
from ..tasks.alicent import AlicentTask

if TYPE_CHECKING:
    from ..agents.base import BaseSurveyAgent

logger = logging.getLogger("workflows.alicent")


class AlicentWorkflow:
    """Alicent's survey creation workflow."""

    def __init__(self, agent: "BaseSurveyAgent") -> None:
        self._agent = agent

    async def run(self) -> CompleteSurveyData | None:
        """Run the survey creation conversation."""
        try:
            # Greet the user automatically
            self._agent.session.generate_reply(
                instructions="Introduce yourself, greet the user warmly, and ask what kind of survey they'd like to create."
            )

            result = await AlicentTask(self._agent)
            if result:
                logger.info(f"Survey created: {result.survey_title}")
            return result

        except Exception as e:
            logger.error(f"Survey creation failed: {e}", exc_info=True)
            await self._agent.session.generate_reply(
                instructions="Apologize briefly for the issue and ask what survey they'd like to create."
            )
            return None
