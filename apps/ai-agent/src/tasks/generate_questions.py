"""Task for generating survey questions using LLM."""

import json
import logging
import uuid

from livekit.agents import AgentSession, llm

from ..models.survey import SurveyQuestion

logger = logging.getLogger("tasks.generate_questions")

QUESTION_GENERATION_PROMPT = """Generate survey questions based on the following parameters:

Survey Title: {survey_title}
Estimated Duration: {estimated_duration}
Topics to Cover: {topics}
Desired Tone: {tones}

Guidelines based on duration:
- 1-2 minutes: 1-2 questions
- 3-5 minutes: 2-4 questions
- 5-10 minutes: 4-6 questions
- 10-15 minutes: 5-8 questions
- 15-30 minutes: 6-10 questions
- 30+ minutes: 8-12 questions

Generate questions as a JSON array:
[{{"question": "text", "purpose": "why important"}}]

Return ONLY the JSON array."""


async def generate_survey_questions(
    session: AgentSession,
    survey_title: str,
    estimated_duration: str,
    topics: list[str],
    survey_tones: list[str],
    max_retries: int = 3,
) -> tuple[list[SurveyQuestion], str] | None:
    """Generate survey questions using LLM. Returns (questions, first_question_id)."""
    prompt = QUESTION_GENERATION_PROMPT.format(
        survey_title=survey_title,
        estimated_duration=estimated_duration,
        topics=", ".join(topics),
        tones=", ".join(survey_tones),
    )

    if session.llm is None:
        logger.error("No LLM configured in session")
        return None

    if not isinstance(session.llm, llm.LLM):
        logger.error("Session LLM is not a standard LLM (may be RealtimeModel)")
        return None

    for attempt in range(max_retries):
        try:
            chat_ctx = llm.ChatContext()
            chat_ctx.add_message(role="user", content=prompt)

            response_text = ""
            async for chunk in session.llm.chat(chat_ctx=chat_ctx):
                if chunk.delta and chunk.delta.content:
                    response_text += chunk.delta.content

            questions = _parse_and_build_questions(response_text)
            if questions:
                return questions, questions[0].question_id
        except Exception as e:
            logger.warning(f"Question generation attempt {attempt + 1} failed: {e}")

    return None


def _parse_and_build_questions(response_text: str) -> list[SurveyQuestion] | None:
    """Parse LLM response and build linked question chain."""
    try:
        text = response_text.strip()
        start, end = text.find("["), text.rfind("]")
        if start == -1 or end == -1 or end <= start:
            return None

        data = json.loads(text[start : end + 1])
        if not isinstance(data, list) or not data:
            return None

        question_ids = [str(uuid.uuid4()) for _ in data]
        questions = []
        for i, q in enumerate(data):
            if not isinstance(q, dict) or "question" not in q:
                return None
            questions.append(
                SurveyQuestion(
                    question_id=question_ids[i],
                    question_text=q.get("question", ""),
                    question_purpose=q.get("purpose", ""),
                    next_question_id=question_ids[i + 1] if i < len(data) - 1 else "",
                )
            )
        return questions
    except json.JSONDecodeError:
        return None
