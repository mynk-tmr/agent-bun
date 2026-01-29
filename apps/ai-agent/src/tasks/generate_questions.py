"""Task for generating survey questions using LLM."""

import logging
import uuid

from livekit.agents import AgentSession

from ..models.survey import SurveyQuestion
from ..utils import extract_json_array, llm_chat

logger = logging.getLogger("tasks.generate_questions")

PROMPT = """Generate survey questions as JSON array.
Title: {title} | Duration: {duration} | Topics: {topics} | Tone: {tones}

Question count by duration: 1-2min=1-2, 3-5min=2-4, 5-10min=4-6, 10-15min=5-8, 15-30min=6-10, 30+min=8-12

Output: [{{"question": "text", "purpose": "why"}}]
JSON only."""


async def generate_survey_questions(
    session: AgentSession,
    survey_title: str,
    estimated_duration: str,
    topics: list[str],
    survey_tones: list[str],
    max_retries: int = 3,
) -> tuple[list[SurveyQuestion], str] | None:
    """Generate survey questions using LLM. Returns (questions, first_question_id)."""
    prompt = PROMPT.format(
        title=survey_title,
        duration=estimated_duration,
        topics=", ".join(topics),
        tones=", ".join(survey_tones),
    )

    for _ in range(max_retries):
        response = await llm_chat(session, prompt)
        if response:
            questions = _parse_questions(response)
            if questions:
                return questions, questions[0].question_id
    return None


def _parse_questions(text: str) -> list[SurveyQuestion] | None:
    """Parse LLM response and build linked question chain."""
    data = extract_json_array(text)
    if not data or not isinstance(data, list):
        return None

    ids = [str(uuid.uuid4()) for _ in data]
    questions = []
    for i, q in enumerate(data):
        if not isinstance(q, dict) or "question" not in q:
            return None
        questions.append(
            SurveyQuestion(
                question_id=ids[i],
                question_text=q.get("question", ""),
                question_purpose=q.get("purpose", ""),
                next_question_id=ids[i + 1] if i < len(data) - 1 else "",
            )
        )
    return questions
