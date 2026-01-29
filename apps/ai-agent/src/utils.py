"""Shared utilities for the ai-agent."""

import json
import logging
import re

from livekit.agents import AgentSession, llm

logger = logging.getLogger("utils")


async def llm_chat(
    session: AgentSession,
    prompt: str,
    max_retries: int = 3,
) -> str | None:
    """Execute LLM chat with retry logic.

    Args:
        session: Agent session with LLM access
        prompt: The prompt to send
        max_retries: Maximum retry attempts

    Returns:
        Response text if successful, None otherwise
    """
    if not session.llm or not isinstance(session.llm, llm.LLM):
        logger.error("Invalid LLM configuration")
        return None

    for attempt in range(max_retries):
        try:
            chat_ctx = llm.ChatContext()
            chat_ctx.add_message(role="user", content=prompt)
            response = ""
            async for chunk in session.llm.chat(chat_ctx=chat_ctx):
                if chunk.delta and chunk.delta.content:
                    response += chunk.delta.content
            return response
        except Exception as e:
            logger.warning(f"LLM chat attempt {attempt + 1} failed: {e}")
    return None


def extract_json_array(text: str) -> list | None:
    """Extract JSON array from text that may contain other content."""
    match = re.search(r"\[[\s\S]*\]", text)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    return None


def extract_json_object(text: str) -> dict | None:
    """Extract JSON object from text that may contain other content."""
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    return None
