"""Task for executing a survey with a user."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool

from ..models.session import SurveyTemplate

logger = logging.getLogger("tasks.survey_execution")


class SurveyExecutionTask(AgentTask[str]):
    """Task for executing a survey and collecting responses."""

    def __init__(self, template: SurveyTemplate) -> None:
        """Initialize survey execution task.

        Args:
            template: Survey template with questions
        """
        self._template = template
        self._conversation_history: list[str] = []

        # Build questions context
        questions_context = "\n".join(
            f"- {q.question_text}" for q in template.questions
        )

        super().__init__(
            instructions=f"""You are conducting the "{template.title}" survey.

Survey Details:
- Duration: {template.estimated_duration}
- Style: {template.style}
- Topics: {', '.join(template.topics)}

Questions to ask:
{questions_context}

Guidelines:
- Ask questions one at a time in a conversational manner
- Listen to responses and acknowledge them naturally
- Keep the tone {', '.join(template.tones)}
- Do not use emojis or special formatting
- When all questions have been answered, call notify_survey_completed with is_completed=True
- Be patient and allow users to elaborate if they wish"""
        )

    async def on_enter(self) -> None:
        """Start the survey by greeting and asking the first question."""
        logger.info(f"Starting survey execution: {self._template.title}")

        first_question = (
            self._template.questions[0].question_text
            if self._template.questions
            else "How are you doing today?"
        )

        await self.session.generate_reply(
            instructions=f"""Welcome the user to the "{self._template.title}" survey.
            Briefly explain what the survey is about.
            Then ask the first question: {first_question}
            Keep it natural and conversational.
            Do not use emojis or special formatting."""
        )

    @function_tool
    async def notify_survey_completed(
        self, ctx: RunContext, is_completed: bool
    ) -> str:
        """Notify that the survey has been completed.

        Args:
            is_completed: True when all questions have been answered
        """
        if is_completed:
            logger.info("Survey execution completed")

            # Collect conversation history from session
            history_text = self._collect_conversation_history()

            if not self.done():
                self.complete(history_text)

            return "Survey marked as complete."
        else:
            return "Survey continues."

    def _collect_conversation_history(self) -> str:
        """Collect conversation history from the session.

        Returns:
            Formatted conversation history as text
        """
        history_parts = []

        try:
            # Access session history if available
            if hasattr(self.session, "history"):
                for item in self.session.history.items:
                    role = getattr(item, "role", "unknown")
                    content = getattr(item, "content", str(item))
                    prefix = "Assistant" if role == "assistant" else "User"
                    history_parts.append(f"{prefix}: {content}")
        except Exception as e:
            logger.warning(f"Could not collect conversation history: {e}")

        return "\n".join(history_parts) if history_parts else "No history available"
