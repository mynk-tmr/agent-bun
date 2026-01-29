"""Base agent class for survey agents."""

from typing import Any

from livekit.agents import Agent


class BaseSurveyAgent(Agent):
    """Base class for survey-related agents with room management."""

    def __init__(self, instructions: str) -> None:
        super().__init__(instructions=instructions.strip())
        self._room: Any = None

    def set_room(self, room: Any) -> None:
        self._room = room
