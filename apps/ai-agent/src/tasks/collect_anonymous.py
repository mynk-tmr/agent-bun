"""Task for collecting anonymous preference from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool

logger = logging.getLogger("tasks.collect_anonymous")


class CollectAnonymousTask(AgentTask[bool]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask if "{survey_title}" responses should be anonymous.
Mention that anonymous surveys encourage honest feedback.
When they respond, call update_anonymous_preference with their choice."""
        )

    @function_tool
    async def update_anonymous_preference(self, ctx: RunContext, user_response: str, is_anonymous: bool) -> None:
        """Save the anonymity preference. Call after user responds.
        Args: user_response (what user said), is_anonymous (true if anonymous, false otherwise)."""
        logger.info(f"Anonymous: {is_anonymous}")
        self.complete(is_anonymous)
