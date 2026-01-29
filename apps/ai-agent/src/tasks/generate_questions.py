"""Task for generating survey questions using LLM."""

import json
import logging
import uuid

from livekit.agents import AgentSession

from ..models.survey import SurveyQuestion, SurveyQuestionsResult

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

Generate questions as a JSON array with this structure:
[
    {{"question": "Your question text here", "purpose": "Why this question is important"}}
]

Requirements:
- Questions should be clear and easy to understand when spoken aloud
- Questions should cover the specified topics
- Tone should match the specified preferences
- Keep questions concise for voice interaction
- Return ONLY the JSON array, no other text"""


async def generate_survey_questions(
    session: AgentSession,
    survey_title: str,
    estimated_duration: str,
    topics: list[str],
    survey_tones: list[str],
    max_retries: int = 3,
) -> SurveyQuestionsResult | None:
    """Generate survey questions using LLM.

    Args:
        session: Agent session with LLM access
        survey_title: Title of the survey
        estimated_duration: Expected survey duration
        topics: Topics to cover
        survey_tones: Desired tones
        max_retries: Maximum retry attempts

    Returns:
        SurveyQuestionsResult if successful, None otherwise
    """
    prompt = QUESTION_GENERATION_PROMPT.format(
        survey_title=survey_title,
        estimated_duration=estimated_duration,
        topics=", ".join(topics),
        tones=", ".join(survey_tones),
    )

    for attempt in range(max_retries):
        try:
            logger.info(f"Generating questions (attempt {attempt + 1}/{max_retries})")

            # Use the session's LLM to generate questions
            response = await session.llm.chat(
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7 + (attempt * 0.1),  # Increase temperature on retries
            )

            response_text = response.content if hasattr(response, "content") else str(response)

            # Try to extract JSON from response
            questions_data = _parse_questions_json(response_text)

            if questions_data:
                questions = _build_question_chain(questions_data)
                if questions:
                    logger.info(f"Generated {len(questions)} questions")
                    return SurveyQuestionsResult(
                        questions=questions,
                        first_question_id=questions[0].question_id,
                    )

        except Exception as e:
            logger.warning(f"Question generation attempt {attempt + 1} failed: {e}")

    logger.error("Failed to generate questions after all retries")
    return None


def _parse_questions_json(response_text: str) -> list[dict] | None:
    """Parse questions from LLM response.

    Args:
        response_text: Raw LLM response

    Returns:
        List of question dictionaries if valid, None otherwise
    """
    try:
        # Try to find JSON array in response
        text = response_text.strip()

        # Find the JSON array bounds
        start = text.find("[")
        end = text.rfind("]")

        if start != -1 and end != -1 and end > start:
            json_str = text[start : end + 1]
            data = json.loads(json_str)

            if isinstance(data, list) and len(data) > 0:
                # Validate structure
                for item in data:
                    if not isinstance(item, dict):
                        return None
                    if "question" not in item:
                        return None
                return data

    except json.JSONDecodeError:
        pass

    return None


def _build_question_chain(questions_data: list[dict]) -> list[SurveyQuestion]:
    """Build linked question chain from raw data.

    Args:
        questions_data: List of question dictionaries

    Returns:
        List of SurveyQuestion with linked IDs
    """
    questions = []

    # Generate IDs first
    question_ids = [str(uuid.uuid4()) for _ in questions_data]

    for i, q_data in enumerate(questions_data):
        next_id = question_ids[i + 1] if i < len(questions_data) - 1 else ""

        question = SurveyQuestion(
            question_id=question_ids[i],
            question_text=q_data.get("question", ""),
            question_purpose=q_data.get("purpose", ""),
            next_question_id=next_id,
        )
        questions.append(question)

    return questions
