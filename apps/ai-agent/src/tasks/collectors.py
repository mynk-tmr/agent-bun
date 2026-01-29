"""Tasks for collecting survey configuration from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collectors")

VALID_DURATIONS = ["1 to 2 minutes", "3 to 5 minutes", "5 to 10 minutes", "10 to 15 minutes", "15 to 30 minutes", "30+ minutes"]
VALID_TONES = ["formal", "casual", "friendly", "professional", "conversational", "neutral"]
TOOL_ACK = "Saved. Acknowledge and continue."


def _retry(is_retry: bool) -> str:
    return "The previous response wasn't clear. " if is_retry else ""


class CollectTitleTask(AgentTask[str]):
    def __init__(self, is_retry: bool = False) -> None:
        super().__init__(instructions=f"{_retry(is_retry)}Ask what kind of survey they want to create.")

    @function_tool
    async def update_survey_title(self, ctx: RunContext, title: str) -> str:
        """Save the survey title. Call after user describes their survey."""
        title = (title or "").strip()
        if not title:
            raise ToolError("Title cannot be empty.")
        if len(title) > 100:
            raise ToolError("Title too long (max 100 chars).")
        logger.info(f"Survey title: '{title}'")
        self.complete(title)
        return TOOL_ACK


class CollectDurationTask(AgentTask[str]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(instructions=f"{_retry(is_retry)}Ask how long the survey should take to complete.")

    @function_tool
    async def update_survey_duration(self, ctx: RunContext, duration: str) -> str:
        """Save the survey duration. Call after user indicates duration preference."""
        duration = (duration or "").strip()
        if not duration:
            raise ToolError("Duration cannot be empty.")
        matched = next((v for v in VALID_DURATIONS if v.lower() in duration.lower() or duration.lower() in v.lower()), None)
        if not matched and any(c.isdigit() for c in duration):
            matched = duration
        if not matched:
            raise ToolError(f"Invalid duration. Use: {', '.join(VALID_DURATIONS)}")
        logger.info(f"Survey duration: '{matched}'")
        self.complete(matched)
        return TOOL_ACK


class CollectTopicsTask(AgentTask[list[str]]):
    def __init__(self, survey_title: str, estimated_duration: str, is_retry: bool = False) -> None:
        super().__init__(instructions=f"{_retry(is_retry)}Ask what topics or areas the survey should cover.")

    @function_tool
    async def update_survey_topics(self, ctx: RunContext, topics: list[str]) -> str:
        """Save the survey topics. Call after user describes topics."""
        clean = [t.strip() for t in (topics or []) if t and t.strip()]
        if not clean:
            raise ToolError("Provide at least one topic.")
        logger.info(f"Survey topics: {clean[:10]}")
        self.complete(clean[:10])
        return TOOL_ACK


class CollectToneTask(AgentTask[list[str]]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(instructions=f"{_retry(is_retry)}Ask what tone or style of language the survey should use.")

    @function_tool
    async def update_survey_tone(self, ctx: RunContext, tones: list[str]) -> str:
        """Save the survey tone(s). Call after user indicates tone preference."""
        if not tones:
            raise ToolError("Select at least one tone.")
        clean = [t for t in (t.strip().lower() for t in tones if t) if t in VALID_TONES]
        if not clean:
            raise ToolError(f"Invalid tones. Use: {', '.join(VALID_TONES)}")
        logger.info(f"Survey tones: {clean}")
        self.complete(clean)
        return TOOL_ACK


class CollectStyleTask(AgentTask[str]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(instructions=f"{_retry(is_retry)}Ask if they want quick focused questions or longer in-depth ones.")

    @function_tool
    async def update_survey_style(self, ctx: RunContext, style: str) -> str:
        """Save the survey style. Call with "pulse" for quick or "interview" for in-depth."""
        s = (style or "").strip().lower()
        s = "interview" if "interview" in s else "pulse"
        logger.info(f"Survey style: '{s}'")
        self.complete(s)
        return TOOL_ACK


class CollectAnonymousTask(AgentTask[bool]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(instructions=f"{_retry(is_retry)}Ask if responses should be anonymous.")

    @function_tool
    async def update_anonymous_preference(self, ctx: RunContext, is_anonymous: bool) -> str:
        """Save the anonymity preference. Call with true if anonymous, false otherwise."""
        logger.info(f"Anonymous: {is_anonymous}")
        self.complete(is_anonymous)
        return TOOL_ACK


class CollectMultipleAttemptsTask(AgentTask[bool]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(instructions=f"{_retry(is_retry)}Ask if people can take the survey more than once.")

    @function_tool
    async def update_multiple_attempts(self, ctx: RunContext, allows_multiple: bool) -> str:
        """Save the multiple attempts preference. Call with true if allowed, false otherwise."""
        logger.info(f"Multiple attempts: {allows_multiple}")
        self.complete(allows_multiple)
        return TOOL_ACK
