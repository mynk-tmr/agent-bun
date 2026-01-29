"""Task for collecting survey tone from user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.collect_tone")

VALID_TONES = [
    "formal",
    "casual",
    "friendly",
    "professional",
    "conversational",
    "neutral",
]


class CollectToneTask(AgentTask[list[str]]):
    """Task for collecting desired survey tone from user."""

    def __init__(self, survey_title: str, is_retry: bool = False) -> None:
        """Initialize tone collection task.

        Args:
            survey_title: The survey title for context
            is_retry: Whether this is a retry attempt
        """
        self._survey_title = survey_title
        self._is_retry = is_retry
        self._question_asked = False
        super().__init__(
            instructions=f"""You are collecting the desired tone for a "{survey_title}" survey.
            Ask what tone the survey questions should have.
            Options include: {', '.join(VALID_TONES)}.
            Users can select multiple tones.
            ONLY call update_survey_tone after user provides a response.
            Do NOT call update_survey_tone directly without user input."""
        )

    async def on_enter(self) -> None:
        """Ask the user about survey tone."""
        if self._is_retry:
            await self.session.generate_reply(
                instructions=f"""The tone preference wasn't clear.
                Ask again what tone they want for the "{self._survey_title}" survey.
                Mention options like formal, casual, friendly, professional, or conversational.
                ONLY call update_survey_tone after user responds.
                Do NOT call update_survey_tone directly."""
            )
        else:
            await self.session.generate_reply(
                instructions=f"""Ask what tone they want for the "{self._survey_title}" survey questions.
                Should it be formal, casual, friendly, professional, or conversational?
                They can choose multiple tones.
                ONLY call update_survey_tone after user responds.
                Do NOT call update_survey_tone directly."""
            )
        self._question_asked = True

    @function_tool
    async def update_survey_tone(
        self, ctx: RunContext, user_response: str, tones: list[str]
    ) -> None:
        """Update the survey tone based on user's response.

        Args:
            user_response: What the user said about tone
            tones: List of extracted tones
        """
        if not self._question_asked:
            raise ToolError(
                "Question must be asked before calling update_survey_tone."
            )

        tones = tones or []

        if not tones:
            raise ToolError("Tones list cannot be empty. Please extract at least one tone.")

        # Clean and validate tones
        clean_tones = []
        for tone in tones:
            clean_tone = tone.strip().lower()
            if clean_tone:
                # Try to match to valid tones
                matched = False
                for valid in VALID_TONES:
                    if valid in clean_tone or clean_tone in valid:
                        clean_tones.append(valid)
                        matched = True
                        break
                if not matched:
                    clean_tones.append(clean_tone)  # Accept custom tone

        if not clean_tones:
            raise ToolError("No valid tones found. Please try again.")

        # Remove duplicates while preserving order
        seen = set()
        unique_tones = []
        for tone in clean_tones:
            if tone not in seen:
                seen.add(tone)
                unique_tones.append(tone)

        logger.info(f"Survey tones collected: {unique_tones}")

        if not self.done():
            self.complete(unique_tones)
