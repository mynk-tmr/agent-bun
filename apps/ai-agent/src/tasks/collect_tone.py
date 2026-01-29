"""Task for collecting survey tone from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collect_tone")

VALID_TONES = ["formal", "casual", "friendly", "professional", "conversational", "neutral"]


class CollectToneTask(AgentTask[list[str]]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask what tone the "{survey_title}" survey should have.
Options: {', '.join(VALID_TONES)}. They can choose multiple.
When they respond, call update_survey_tone with their selections."""
        )

    @function_tool
    async def update_survey_tone(self, ctx: RunContext, user_response: str, tones: list[str]) -> None:
        """Save the survey tone(s). Call after user indicates tone preference.
        Args: user_response (what user said), tones (list of selected tones)."""
        if not tones:
            raise ToolError("Select at least one tone.")
        clean = list(dict.fromkeys(t.strip().lower() for t in tones if t and t.strip()))
        if not clean:
            raise ToolError("No valid tones found.")
        logger.info(f"Survey tones: {clean}")
        self.complete(clean)
