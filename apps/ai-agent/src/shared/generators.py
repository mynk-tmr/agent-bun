"""LLM-based generators for survey questions and summaries."""

import logging
import uuid

from livekit.agents import AgentSession

from ..models.survey import Summary, SurveyQuestion, SurveySummaries
from .utils import extract_json_array, extract_json_object, llm_chat

logger = logging.getLogger("shared.generators")

QUESTIONS_PROMPT = """Generate survey questions as JSON array.
Title: {title} | Duration: {duration} | Topics: {topics} | Tone: {tones}

Question count by duration: 1 to 2 min=1 to 2, 3 to 5 min=2 to 4, 5 to 10 min=4 to 6, 10 to 15 min=5 to 8, 15 to 30 min=6 to 10, 30+ min=8 to 12

Output: [{{"question": "text", "purpose": "why"}}]
JSON only."""

QUESTIONS_WITH_USER_INPUT_PROMPT = """Refine and expand these user-provided survey questions as JSON array.
Title: {title} | Duration: {duration} | Topics: {topics} | Tone: {tones}

User's questions: {user_questions}

Refine the user's questions for clarity and add more if needed to match the duration.
Question count by duration: 1 to 2 min=1 to 2, 3 to 5 min=2 to 4, 5 to 10 min=4 to 6, 10 to 15 min=5 to 8

Output: [{{"question": "text", "purpose": "why"}}]
JSON only."""

SUMMARY_PROMPT = """Summarize this survey conversation as JSON.

Conversation:
{conversation}

Output 2-5 sections: {{"results": [{{"head": "Topic", "details": ["point1", "point2"]}}]}}
Each section: heading + 2-4 key insights. JSON only."""


async def generate_survey_questions(
    session: AgentSession,
    survey_title: str,
    estimated_duration: str,
    topics: list[str],
    survey_tones: list[str],
    user_questions: list[str] | None = None,
    max_retries: int = 3,
) -> tuple[list[SurveyQuestion], str] | None:
    """Generate survey questions using LLM. Returns (questions, first_question_id).

    If user_questions is provided, refines and expands those questions.
    Otherwise, generates questions from scratch based on topics.
    """
    if user_questions and len(user_questions) > 0:
        prompt = QUESTIONS_WITH_USER_INPUT_PROMPT.format(
            title=survey_title,
            duration=estimated_duration,
            topics=", ".join(topics),
            tones=", ".join(survey_tones),
            user_questions="; ".join(user_questions),
        )
    else:
        prompt = QUESTIONS_PROMPT.format(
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


async def generate_survey_summary(
    session: AgentSession,
    conversation_history: str,
    max_retries: int = 3,
) -> SurveySummaries:
    """Generate summary from survey conversation."""
    prompt = SUMMARY_PROMPT.format(conversation=conversation_history)

    for attempt in range(max_retries):
        logger.info(f"Generating summary (attempt {attempt + 1}/{max_retries})")
        response = await llm_chat(session, prompt)
        if response:
            summaries = _parse_summary(response)
            if summaries:
                logger.info(f"Generated summary with {len(summaries.results)} sections")
                return summaries

    logger.error("Failed to generate summary")
    return SurveySummaries.default()


def _parse_summary(text: str) -> SurveySummaries | None:
    """Parse summary from LLM response."""
    data = extract_json_object(text)
    if not data or "results" not in data or not isinstance(data["results"], list):
        return None

    results = []
    for item in data["results"]:
        if isinstance(item, dict) and "head" in item:
            details = item.get("details", [])
            if not isinstance(details, list):
                details = [str(details)]
            results.append(Summary(head=item["head"], details=[str(d) for d in details]))

    return SurveySummaries(results=results) if results else None
