"""Task for collecting survey title from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collect_title")


class CollectTitleTask(AgentTask[str]):
    def __init__(self, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask what kind of survey the user wants to create.
When they respond, call update_survey_title with their description and a clean title.
Be friendly and conversational."""
        )

    @function_tool
    async def update_survey_title(self, ctx: RunContext, survey_description: str, generated_title: str) -> None:
        """Save the survey title. Call after user describes their survey.
        Args: survey_description (what user said), generated_title (clean title you create)."""
        title = (generated_title or "").strip()
        if not title:
            raise ToolError("Title cannot be empty.")
        if len(title) > 100:
            raise ToolError("Title too long (max 100 chars).")
        logger.info(f"Survey title: '{title}'")
        self.complete(title)
