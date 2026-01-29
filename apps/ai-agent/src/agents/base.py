"""Base agent class for survey agents."""

import re
from collections.abc import AsyncGenerator, AsyncIterable

from livekit import rtc
from livekit.agents import Agent
from livekit.agents.voice.agent import ModelSettings
from livekit.agents.voice.io import TimedString


def _strip_function_calls(text: str) -> str:
    """Remove function call tags that some models output as text."""
    # Remove <function=name>{...}</function> patterns
    text = re.sub(r"<function[^>]*>\s*\{[^}]*\}\s*</function>", "", text)
    # Remove <function>...</function> patterns
    text = re.sub(r"<function[^>]*>.*?</function>", "", text, flags=re.DOTALL)
    # Remove standalone function tags
    text = re.sub(r"</?function[^>]*>", "", text)
    return text.strip()


class BaseSurveyAgent(Agent):
    """Base class for survey-related agents with room management."""

    def __init__(self, instructions: str) -> None:
        super().__init__(instructions=instructions.strip())
        self._room: rtc.Room | None = None

    def set_room(self, room: rtc.Room) -> None:
        self._room = room

    async def transcription_node(
        self, text: AsyncIterable[str | TimedString], model_settings: ModelSettings
    ) -> AsyncGenerator[str | TimedString]:
        """Filter out function call text before sending to TTS."""
        async for segment in Agent.default.transcription_node(self, text, model_settings):
            if isinstance(segment, str):
                filtered = _strip_function_calls(segment)
                if filtered:
                    yield filtered
            else:
                # TimedString - convert to str, filter, yield if content remains
                filtered = _strip_function_calls(str(segment))
                if filtered:
                    yield filtered
