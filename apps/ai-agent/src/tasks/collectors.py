"""Tasks for collecting survey configuration from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collectors")

VALID_DURATIONS = ["1 to 2 minutes", "3 to 5 minutes", "5 to 10 minutes", "10 to 15 minutes", "15 to 30 minutes", "30+ minutes"]
VALID_TONES = ["formal", "casual", "friendly", "professional", "conversational", "neutral"]
TOOL_ACK = "Saved. Acknowledge and continue."
ALREADY_DONE = "Already saved. Continue to the next step."


def _safe_complete(task: AgentTask, value) -> str:
    """Complete task if not already done. Returns appropriate acknowledgment."""
    try:
        task.complete(value)
        return TOOL_ACK
    except RuntimeError:
        return ALREADY_DONE


def _retry(is_retry: bool) -> str:
    return "The previous response wasn't clear. " if is_retry else ""


VOICE_PREFIX = "Reply in one or two plain sentences, NO lists or formatting. "


class CollectTitleTask(AgentTask[str]):
    def __init__(self, is_retry: bool = False) -> None:
        super().__init__(instructions=f"{VOICE_PREFIX}{_retry(is_retry)}Ask what kind of survey they want to create. Wait for their answer, then save the title.")

    @function_tool
    async def update_survey_title(self, ctx: RunContext, title: str) -> str:
        """Save the survey title. Call ONLY after user describes their survey topic. DO NOT call if user is asking a question."""
        title = (title or "").strip()
        if not title:
            raise ToolError("Title cannot be empty.")
        if len(title) > 100:
            raise ToolError("Title too long (max 100 chars).")
        logger.info(f"Survey title: '{title}'")
        return _safe_complete(self, title)


class CollectDurationTask(AgentTask[str]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(instructions=f"{VOICE_PREFIX}{_retry(is_retry)}Survey about: {survey_title}. Ask how long they want this survey to take.")

    @function_tool
    async def update_survey_duration(self, ctx: RunContext, duration: str) -> str:
        """Save duration. Call ONLY when user gives a time like '5 minutes'. DO NOT call if they mention topics or other info."""
        duration = (duration or "").strip()
        if not duration:
            raise ToolError("Duration cannot be empty.")
        matched = next((v for v in VALID_DURATIONS if v.lower() in duration.lower() or duration.lower() in v.lower()), None)
        if not matched and any(c.isdigit() for c in duration):
            matched = duration
        if not matched:
            raise ToolError(f"Invalid duration. Use: {', '.join(VALID_DURATIONS)}")
        logger.info(f"Survey duration: '{matched}'")
        return _safe_complete(self, matched)


class CollectTopicsTask(AgentTask[list[str]]):
    def __init__(self, survey_title: str, estimated_duration: str, is_retry: bool = False) -> None:
        super().__init__(instructions=f"{VOICE_PREFIX}{_retry(is_retry)}Survey about: {survey_title} ({estimated_duration}). Ask what topics about {survey_title} they want to cover.")

    @function_tool
    async def update_survey_topics(self, ctx: RunContext, topics: list[str]) -> str:
        """Save topics. Call ONLY when user lists specific topic areas. DO NOT call if they ask for suggestions or clarification."""
        clean = [t.strip() for t in (topics or []) if t and t.strip()]
        if not clean:
            raise ToolError("Provide at least one topic.")
        logger.info(f"Survey topics: {clean[:10]}")
        return _safe_complete(self, clean[:10])


class CollectToneTask(AgentTask[list[str]]):
    def __init__(self, survey_title: str, topics: list[str] | None = None, is_retry: bool = False) -> None:
        topics_str = ", ".join(topics) if topics else "general"
        super().__init__(instructions=f"{VOICE_PREFIX}{_retry(is_retry)}Survey about: {survey_title} (topics: {topics_str}). Ask what tone they prefer, like friendly, formal, or casual.")

    @function_tool
    async def update_survey_tone(self, ctx: RunContext, tones: list[str]) -> str:
        """Save tone. Call ONLY when user picks a tone (friendly, formal, casual, etc). DO NOT call for other responses."""
        if not tones:
            raise ToolError("Select at least one tone.")
        clean = [t for t in (t.strip().lower() for t in tones if t) if t in VALID_TONES]
        if not clean:
            raise ToolError(f"Invalid tones. Use: {', '.join(VALID_TONES)}")
        logger.info(f"Survey tones: {clean}")
        return _safe_complete(self, clean)


class CollectStyleTask(AgentTask[str]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(instructions=f"{VOICE_PREFIX}{_retry(is_retry)}Survey about: {survey_title}. Ask if they prefer quick focused questions or longer detailed ones.")

    @function_tool
    async def update_survey_style(self, ctx: RunContext, style: str) -> str:
        """Save style. Call with 'pulse' for quick/focused or 'interview' for detailed/in-depth. DO NOT call for other responses."""
        s = (style or "").strip().lower()
        s = "interview" if "interview" in s else "pulse"
        logger.info(f"Survey style: '{s}'")
        return _safe_complete(self, s)


class CollectAnonymousTask(AgentTask[bool]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(instructions=f"{VOICE_PREFIX}{_retry(is_retry)}Survey about: {survey_title}. Ask if they want responses to be anonymous or identified.")

    @function_tool
    async def update_anonymous_preference(self, ctx: RunContext, is_anonymous: bool) -> str:
        """Save anonymity choice. Call ONLY when user clearly says yes/no to anonymous. DO NOT call for unclear responses."""
        logger.info(f"Anonymous: {is_anonymous}")
        return _safe_complete(self, is_anonymous)


class CollectMultipleAttemptsTask(AgentTask[bool]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(instructions=f"{VOICE_PREFIX}{_retry(is_retry)}Survey about: {survey_title}. Ask if the same person can take this survey more than once.")

    @function_tool
    async def update_multiple_attempts(self, ctx: RunContext, allows_multiple: bool) -> str:
        """Save multiple attempts choice. Call ONLY when user clearly says yes/no. DO NOT call for unclear responses."""
        logger.info(f"Multiple attempts: {allows_multiple}")
        return _safe_complete(self, allows_multiple)
