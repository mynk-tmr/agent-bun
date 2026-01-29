"""Task for executing a survey with a user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool

from ..models.session import SurveyTemplate

logger = logging.getLogger("tasks.survey_execution")


class SurveyExecutionTask(AgentTask[str]):
    """Task for executing a survey and collecting responses."""

    def __init__(self, template: SurveyTemplate) -> None:
        self._template = template
        questions = "\n".join(f"- {q.question_text}" for q in template.questions)

        super().__init__(
            instructions=f"""Conduct "{template.title}" survey ({template.estimated_duration}, {template.style}).
Topics: {', '.join(template.topics)}. Tone: {', '.join(template.tones)}.

Questions:
{questions}

Ask one at a time, acknowledge responses naturally. Call notify_survey_completed(is_completed=True) when done. No emojis."""
        )

    async def on_enter(self) -> None:
        """Start the survey."""
        logger.info(f"Starting survey: {self._template.title}")
        first_q = self._template.questions[0].question_text if self._template.questions else "How are you today?"

        await self.session.generate_reply(
            instructions=f'Welcome to "{self._template.title}" survey. Brief intro, then ask: {first_q}'
        )

    @function_tool
    async def notify_survey_completed(self, ctx: RunContext, is_completed: bool) -> str:
        """Mark survey as complete. Args: is_completed (true when all questions answered)."""
        if is_completed:
            logger.info("Survey completed")
            history = self._collect_history()
            if not self.done():
                self.complete(history)
            return "Survey complete."
        return "Survey continues."

    def _collect_history(self) -> str:
        """Collect conversation history from session."""
        parts = []
        try:
            if hasattr(self.session, "history"):
                for item in self.session.history.items:
                    role = getattr(item, "role", "unknown")
                    content = getattr(item, "content", str(item))
                    parts.append(f"{'Assistant' if role == 'assistant' else 'User'}: {content}")
        except Exception as e:
            logger.warning(f"Could not collect history: {e}")
        return "\n".join(parts) if parts else "No history available"
