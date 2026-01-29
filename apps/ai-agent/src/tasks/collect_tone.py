"""Task for collecting survey tone from user."""

import logging

from livekit.agents import RunContext
from livekit.agents.llm import function_tool

from .base_collection import BaseCollectionTask

logger = logging.getLogger("tasks.collect_tone")

VALID_TONES = ["formal", "casual", "friendly", "professional", "conversational", "neutral"]


class CollectToneTask(BaseCollectionTask[list[str]]):
    """Task for collecting desired survey tone from user."""

    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        self._survey_title = survey_title
        super().__init__(
            instructions=f"""Collect tone for "{survey_title}". Options: {', '.join(VALID_TONES)}.
            Users can select multiple tones.""",
            is_retry=is_retry,
        )

    def get_initial_prompt(self) -> str:
        return f'Ask what tone for "{self._survey_title}": formal, casual, friendly, professional, conversational? Can choose multiple.'

    def get_retry_prompt(self) -> str:
        return f'Tone unclear. Ask again for "{self._survey_title}": {", ".join(VALID_TONES)}.'

    @function_tool
    async def update_survey_tone(
        self, ctx: RunContext, user_response: str, tones: list[str]
    ) -> None:
        """Update tone. Args: user_response, tones (list of selected tones)."""
        self.ensure_question_asked("update_survey_tone")

        if not tones:
            from livekit.agents.llm.tool_context import ToolError
            raise ToolError("Select at least one tone.")

        clean = []
        seen = set()
        for t in tones:
            tone = t.strip().lower()
            if tone and tone not in seen:
                # Match to valid tones or accept custom
                matched = next((v for v in VALID_TONES if v in tone or tone in v), tone)
                clean.append(matched)
                seen.add(matched)

        if not clean:
            from livekit.agents.llm.tool_context import ToolError
            raise ToolError("No valid tones found.")

        logger.info(f"Survey tones: {clean}")
        self.complete_if_ready(clean)
