"""Session event handlers for transcript logging."""

import logging

from livekit.agents import AgentSession

logger = logging.getLogger("transcript")


def attach_transcript_logging(session: AgentSession) -> None:
    """Attach transcript logging handlers to session."""

    @session.on("user_input_transcribed")
    def on_user_transcript(transcript):
        if transcript.is_final:
            logger.info(f"[USER] {transcript.transcript}")

    @session.on("conversation_item_added")
    def on_conversation_item(event):
        try:
            item = event.item
            if hasattr(item, "role") and item.role == "assistant":
                if hasattr(item, "content"):
                    parts = []
                    for c in item.content:
                        if hasattr(c, "text"):
                            parts.append(c.text)
                        elif isinstance(c, str):
                            parts.append(c)
                    if parts:
                        logger.info(f"[AGENT] {''.join(parts)}")
        except Exception as e:
            logger.debug(f"conversation_item_added error: {e}")
