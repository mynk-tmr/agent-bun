"""Task for collecting survey duration from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collect_duration")

VALID_DURATIONS = ["1-2 minutes", "3-5 minutes", "5-10 minutes", "10-15 minutes", "15-30 minutes", "30+ minutes"]


class CollectDurationTask(AgentTask[str]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask how long the "{survey_title}" survey should take.
Options: {', '.join(VALID_DURATIONS)}.
When they respond, call update_survey_duration with their choice mapped to one of the valid options."""
        )

    @function_tool
    async def update_survey_duration(self, ctx: RunContext, user_response: str, estimated_duration: str) -> None:
        """Save the survey duration. Call after user indicates duration preference.
        Args: user_response (what user said), estimated_duration (mapped to valid option)."""
        duration = (estimated_duration or "").strip()
        if not duration:
            raise ToolError("Duration cannot be empty.")
        matched = next((v for v in VALID_DURATIONS if v.lower() in duration.lower() or duration.lower() in v.lower()), None)
        if not matched and any(c.isdigit() for c in duration):
            matched = duration
        if not matched:
            raise ToolError(f"Invalid duration. Use: {', '.join(VALID_DURATIONS)}")
        logger.info(f"Survey duration: '{matched}'")
        self.complete(matched)
