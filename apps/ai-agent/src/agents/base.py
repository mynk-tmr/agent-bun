"""Base agent class for survey agents."""

from livekit import rtc
from livekit.agents import Agent


class BaseSurveyAgent(Agent):
    """Base class for survey-related agents with room management."""

    def __init__(self, instructions: str) -> None:
        super().__init__(instructions=instructions.strip())
        self._room: rtc.Room | None = None

    def set_room(self, room: rtc.Room) -> None:
        self._room = room
