"""Base class for collection tasks with shared functionality."""

import logging
from abc import abstractmethod

from livekit.agents import AgentTask
from livekit.agents.llm.tool_context import ToolError

logger = logging.getLogger("tasks.base_collection")


class BaseCollectionTask[T](AgentTask[T]):
    """Base class for all collection tasks with retry and question tracking."""

    def __init__(self, instructions: str, is_retry: bool = False) -> None:
        self._is_retry = is_retry
        self._question_asked = False
        super().__init__(instructions=instructions)

    @abstractmethod
    def get_initial_prompt(self) -> str:
        """Return prompt for first attempt."""
        pass

    @abstractmethod
    def get_retry_prompt(self) -> str:
        """Return prompt for retry attempts."""
        pass

    async def on_enter(self) -> None:
        """Ask the question based on retry state."""
        prompt = self.get_retry_prompt() if self._is_retry else self.get_initial_prompt()
        await self.session.generate_reply(instructions=prompt)
        self._question_asked = True

    def ensure_question_asked(self, tool_name: str) -> None:
        """Raise error if question hasn't been asked yet."""
        if not self._question_asked:
            raise ToolError(f"Ask the question before calling {tool_name}.")

    def complete_if_ready(self, result: T) -> None:
        """Complete the task if not already done."""
        if not self.done():
            self.complete(result)
