"""Task for generating survey execution summary using LLM."""

import json
import logging

from livekit.agents import AgentSession, llm

from ..models.survey import Summary, SurveySummaries

logger = logging.getLogger("tasks.summary_generator")

SUMMARY_GENERATION_PROMPT = """Analyze the following survey conversation and generate a summary.

Conversation:
{conversation_history}

Generate a JSON response with this structure:
{{
    "results": [
        {{
            "head": "Brief topic heading",
            "details": ["Key point 1", "Key point 2", "Key point 3"]
        }}
    ]
}}

Requirements:
- Create 2-5 summary sections based on the conversation
- Each section should have a clear heading and 2-4 detail points
- Extract the key insights and responses from the conversation
- Keep summaries concise and actionable
- Return ONLY the JSON, no other text"""


async def generate_survey_summary(
    session: AgentSession,
    conversation_history: str,
    max_retries: int = 3,
) -> SurveySummaries | None:
    """Generate summary from survey conversation.

    Args:
        session: Agent session with LLM access
        conversation_history: Formatted conversation text
        max_retries: Maximum retry attempts

    Returns:
        SurveySummaries if successful, None otherwise
    """
    prompt = SUMMARY_GENERATION_PROMPT.format(
        conversation_history=conversation_history
    )

    if session.llm is None:
        logger.error("No LLM configured in session")
        return _default_summary()

    if not isinstance(session.llm, llm.LLM):
        logger.error("Session LLM is not a standard LLM (may be RealtimeModel)")
        return _default_summary()

    for attempt in range(max_retries):
        try:
            logger.info(f"Generating summary (attempt {attempt + 1}/{max_retries})")

            chat_ctx = llm.ChatContext()
            chat_ctx.add_message(role="user", content=prompt)

            response_text = ""
            async for chunk in session.llm.chat(chat_ctx=chat_ctx):
                if chunk.delta and chunk.delta.content:
                    response_text += chunk.delta.content

            summaries = _parse_summary_json(response_text)

            if summaries:
                logger.info(f"Generated summary with {len(summaries.results)} sections")
                return summaries

        except Exception as e:
            logger.warning(f"Summary generation attempt {attempt + 1} failed: {e}")

    logger.error("Failed to generate summary after all retries")
    return _default_summary()


def _default_summary() -> SurveySummaries:
    """Return a default summary when generation fails."""
    return SurveySummaries(
        results=[
            Summary(
                head="Survey Completed",
                details=[
                    "The survey conversation was recorded",
                    "Summary generation encountered issues",
                ],
            )
        ]
    )


def _parse_summary_json(response_text: str) -> SurveySummaries | None:
    """Parse summary from LLM response.

    Args:
        response_text: Raw LLM response

    Returns:
        SurveySummaries if valid, None otherwise
    """
    try:
        text = response_text.strip()

        # Find JSON object bounds
        start = text.find("{")
        end = text.rfind("}")

        if start != -1 and end != -1 and end > start:
            json_str = text[start : end + 1]
            data = json.loads(json_str)

            if "results" in data and isinstance(data["results"], list):
                results = []
                for item in data["results"]:
                    if isinstance(item, dict) and "head" in item:
                        head = item.get("head", "")
                        details = item.get("details", [])
                        if isinstance(details, list):
                            details = [str(d) for d in details]
                        else:
                            details = [str(details)]
                        results.append(Summary(head=head, details=details))

                if results:
                    return SurveySummaries(results=results)

    except json.JSONDecodeError:
        pass

    return None
