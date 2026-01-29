"""Task for executing a survey with a user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool

from ..models.session import SurveyTemplate

logger = logging.getLogger("tasks.survey_execution")


class SurveyExecutionTask(AgentTask[str]):
    def __init__(self, template: SurveyTemplate) -> None:
        self._template = template
        questions = "\n".join(f"- {q.question_text}" for q in template.questions)

        super().__init__(
            instructions=f"""Conduct "{template.title}" survey ({template.estimated_duration}, {template.style}).
Tone: {', '.join(template.tones)}.

Questions:
{questions}

Welcome user, ask questions one at a time, acknowledge responses. Call notify_survey_completed when done. No emojis."""
        )

    @function_tool
    async def notify_survey_completed(self, ctx: RunContext, is_completed: bool) -> str:
        """Mark survey complete. Args: is_completed (true when all questions answered)."""
        if is_completed:
            logger.info("Survey completed")
            history = self._collect_history()
            if not self.done():
                self.complete(history)
            return "Survey complete."
        return "Continue survey."

    def _collect_history(self) -> str:
        parts = []
        try:
            if hasattr(self.session, "history"):
                for item in self.session.history.items:
                    role = getattr(item, "role", "unknown")
                    content = getattr(item, "content", str(item))
                    parts.append(f"{'Assistant' if role == 'assistant' else 'User'}: {content}")
        except Exception as e:
            logger.warning(f"Could not collect history: {e}")
        return "\n".join(parts) if parts else "No history"
