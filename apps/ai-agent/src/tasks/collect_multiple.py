"""Task for collecting multiple attempts preference from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool

logger = logging.getLogger("tasks.collect_multiple")


class CollectMultipleAttemptsTask(AgentTask[bool]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask if people should be allowed to take "{survey_title}" multiple times.
Mention this is useful for tracking changes over time.
When they respond, call update_multiple_attempts with their choice."""
        )

    @function_tool
    async def update_multiple_attempts(self, ctx: RunContext, user_response: str, allows_multiple: bool) -> None:
        """Save the multiple attempts preference. Call after user responds.
        Args: user_response (what user said), allows_multiple (true if allowed, false otherwise)."""
        logger.info(f"Multiple attempts: {allows_multiple}")
        self.complete(allows_multiple)
