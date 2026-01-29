"""Task for generating survey execution summary using LLM."""

import logging

from livekit.agents import AgentSession

from ..models.survey import Summary, SurveySummaries
from ..utils import extract_json_object, llm_chat

logger = logging.getLogger("tasks.summary_generator")

PROMPT = """Summarize this survey conversation as JSON.

Conversation:
{conversation}

Output 2-5 sections: {{"results": [{{"head": "Topic", "details": ["point1", "point2"]}}]}}
Each section: heading + 2-4 key insights. JSON only."""


async def generate_survey_summary(
    session: AgentSession,
    conversation_history: str,
    max_retries: int = 3,
) -> SurveySummaries | None:
    """Generate summary from survey conversation."""
    prompt = PROMPT.format(conversation=conversation_history)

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
