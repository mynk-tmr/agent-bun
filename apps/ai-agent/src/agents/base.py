"""Base agent class with common functionality for survey agents."""

import logging
from typing import Any

from livekit.agents import Agent

logger = logging.getLogger("agents.base")


class BaseSurveyAgent(Agent):
    """Base class for survey-related agents with room management."""

    def __init__(self, instructions: str) -> None:
        """Initialize base survey agent.

        Args:
            instructions: System prompt for the agent
        """
        super().__init__(instructions=instructions.strip())
        self._room: Any = None

    def set_room(self, room: Any) -> None:
        """Set the room reference for sending UI updates.

        Args:
            room: LiveKit room instance
        """
        self._room = room
        logger.info("Room reference set for agent")

    @property
    def room(self) -> Any:
        """Get the room reference."""
        return self._room
