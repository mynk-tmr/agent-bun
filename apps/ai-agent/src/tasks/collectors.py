"""Tasks for collecting survey configuration from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collectors")

VALID_DURATIONS = ["1-2 minutes", "3-5 minutes", "5-10 minutes", "10-15 minutes", "15-30 minutes", "30+ minutes"]
VALID_TONES = ["formal", "casual", "friendly", "professional", "conversational", "neutral"]


class CollectTitleTask(AgentTask[str]):
    def __init__(self, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask what kind of survey the user wants to create.
When they respond, call update_survey_title with a clean title."""
        )

    @function_tool
    async def update_survey_title(self, ctx: RunContext, title: str) -> None:
        """Save the survey title. Call after user describes their survey."""
        title = (title or "").strip()
        if not title:
            raise ToolError("Title cannot be empty.")
        if len(title) > 100:
            raise ToolError("Title too long (max 100 chars).")
        logger.info(f"Survey title: '{title}'")
        self.complete(title)


class CollectDurationTask(AgentTask[str]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask how long the "{survey_title}" survey should take.
Options: {', '.join(VALID_DURATIONS)}. Call update_survey_duration with their choice."""
        )

    @function_tool
    async def update_survey_duration(self, ctx: RunContext, duration: str) -> None:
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


class CollectTopicsTask(AgentTask[list[str]]):
    def __init__(self, survey_title: str, estimated_duration: str, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask what main topics the "{survey_title}" survey ({estimated_duration}) should cover.
Encourage 2-5 key areas. Call update_survey_topics with the extracted topics."""
        )

    @function_tool
    async def update_survey_topics(self, ctx: RunContext, topics: list[str]) -> None:
        """Save the survey topics. Call after user describes topics."""
        clean = [t.strip() for t in (topics or []) if t and t.strip()]
        if not clean:
            raise ToolError("Provide at least one topic.")
        logger.info(f"Survey topics: {clean[:10]}")
        self.complete(clean[:10])


class CollectToneTask(AgentTask[list[str]]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask what tone the "{survey_title}" survey should have.
Options: {', '.join(VALID_TONES)}. They can choose multiple. Call update_survey_tone with their selections."""
        )

    @function_tool
    async def update_survey_tone(self, ctx: RunContext, tones: list[str]) -> None:
        """Save the survey tone(s). Call after user indicates tone preference."""
        if not tones:
            raise ToolError("Select at least one tone.")
        clean = [t for t in (t.strip().lower() for t in tones if t) if t in VALID_TONES]
        if not clean:
            raise ToolError(f"Invalid tones. Use: {', '.join(VALID_TONES)}")
        logger.info(f"Survey tones: {clean}")
        self.complete(clean)


class CollectStyleTask(AgentTask[str]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask about the style for "{survey_title}".
Options: pulse (quick) or interview (in-depth). Call update_survey_style with "pulse" or "interview"."""
        )

    @function_tool
    async def update_survey_style(self, ctx: RunContext, style: str) -> None:
        """Save the survey style. Call with "pulse" or "interview"."""
        s = (style or "").strip().lower()
        s = "interview" if "interview" in s else "pulse"
        logger.info(f"Survey style: '{s}'")
        self.complete(s)


class CollectAnonymousTask(AgentTask[bool]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask if "{survey_title}" responses should be anonymous.
Mention anonymous surveys encourage honest feedback. Call update_anonymous_preference with true/false."""
        )

    @function_tool
    async def update_anonymous_preference(self, ctx: RunContext, is_anonymous: bool) -> None:
        """Save the anonymity preference. Call with true if anonymous, false otherwise."""
        logger.info(f"Anonymous: {is_anonymous}")
        self.complete(is_anonymous)


class CollectMultipleAttemptsTask(AgentTask[bool]):
    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        super().__init__(
            instructions=f"""{"The previous response was unclear. " if is_retry else ""}Ask if people should be allowed to take "{survey_title}" multiple times.
Mention useful for tracking changes. Call update_multiple_attempts with true/false."""
        )

    @function_tool
    async def update_multiple_attempts(self, ctx: RunContext, allows_multiple: bool) -> None:
        """Save the multiple attempts preference. Call with true if allowed, false otherwise."""
        logger.info(f"Multiple attempts: {allows_multiple}")
        self.complete(allows_multiple)
