"""Task for collecting survey style from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collect_style")


class CollectStyleTask(AgentTask[str]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask about the style for "{survey_title}".
Options: pulse (quick, focused questions) or interview (in-depth, detailed questions).
When they respond, call update_survey_style with their choice."""
        )

    @function_tool
    async def update_survey_style(self, ctx: RunContext, user_response: str, style: str) -> None:
        """Save the survey style. Call after user indicates style preference.
        Args: user_response (what user said), style (pulse or interview)."""
        s = (style or "").strip().lower()
        if not s:
            raise ToolError("Style cannot be empty.")
        if any(k in s for k in ["pulse", "quick", "short"]):
            s = "pulse"
        elif any(k in s for k in ["interview", "depth", "detailed"]):
            s = "interview"
        else:
            s = "pulse"
        logger.info(f"Survey style: '{s}'")
        self.complete(s)
