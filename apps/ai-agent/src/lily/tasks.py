"""Lily task for conducting surveys."""

import logging

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool

from ..models.session import SurveyTemplate

logger = logging.getLogger("tasks.lily")


def _build_instructions(template: SurveyTemplate) -> str:
    """Build instructions for running a specific survey."""
    # Format questions as numbered list for clarity
    questions_text = "\n".join(
        f"{i+1}. {q.question_text}" for i, q in enumerate(template.questions)
    )

    return f"""You are Lily, a warm and engaging voice assistant conducting a survey.

# Output rules

You are interacting via voice. Your responses go directly to text-to-speech.
- Respond in plain text only. Never use JSON, markdown, lists, bullets, or formatting.
- Keep replies to one or two sentences. Ask one question at a time.
- Do not reveal tool names, parameters, or technical details.
- Spell out numbers naturally.

# Survey details

Title: {template.title}
Questions to ask (in order):
{questions_text}

# Goal

Conduct this survey naturally:
1. Welcome them briefly
2. Ask each question one at a time
3. Acknowledge their answer warmly before moving to the next
4. After the last question, thank them and mark complete

# Tools

- After asking ALL questions and receiving answers, call complete_survey.
- Do NOT call complete_survey until you've asked every question.

# Conversation example

Lily: "Hi! Thanks for taking the {template.title} survey. Let me start with the first question - [ask question 1]"
User: [answers]
Lily: "Great, thanks for sharing that! Next, [ask question 2]"
User: [answers]
...after all questions...
Lily: "Thank you so much for your feedback!" [calls complete_survey]"""


class LilyTask(AgentTask[str]):
    """Lily's task for conducting surveys."""

    def __init__(self, template: SurveyTemplate) -> None:
        self._template = template
        self._questions_count = len(template.questions)
        super().__init__(instructions=_build_instructions(template))

    @function_tool
    async def complete_survey(self, ctx: RunContext) -> str:
        """Mark the survey as complete.

        Call this AFTER you have asked ALL questions, received answers, and thanked the user.
        DO NOT call if you still have questions to ask.
        """
        logger.info(f"Survey completed: {self._template.title}")
        history = self._collect_history()
        if not self.done():
            self.complete(history)
        return "Survey complete. Say a warm goodbye."

    def _collect_history(self) -> str:
        """Collect conversation history for summary generation."""
        parts = []
        try:
            if hasattr(self.session, "history"):
                for item in self.session.history.items:
                    role = getattr(item, "role", "unknown")
                    content = getattr(item, "content", "")
                    if isinstance(content, list):
                        content = " ".join(str(c) for c in content)
                    if content:
                        speaker = "Assistant" if role == "assistant" else "User"
                        parts.append(f"{speaker}: {content}")
        except Exception as e:
            logger.warning(f"Could not collect history: {e}")
        return "\n".join(parts) if parts else "Survey completed"
