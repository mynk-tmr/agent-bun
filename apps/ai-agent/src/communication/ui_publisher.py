"""UI updates via LiveKit data packets."""

import json
import logging
import time
from dataclasses import asdict
from typing import TYPE_CHECKING

from livekit import rtc

from ..models.survey import CompleteSurveyData, SurveySummaries

if TYPE_CHECKING:
    from ..agents.base import BaseSurveyAgent

logger = logging.getLogger("communication.ui_publisher")
UI_RENDER_TOPIC = "ui_render"


async def _send_update(room: rtc.Room, message_type: str, data: dict) -> bool:
    """Send UI update to connected clients."""
    if not room.local_participant:
        logger.warning(f"Room disconnected, cannot send [{message_type}]")
        return False

    try:
        payload = json.dumps({"message_type": message_type, "data": data})
        await room.local_participant.publish_data(payload=payload, topic=UI_RENDER_TOPIC)
        return True
    except Exception as e:
        logger.error(f"Failed to send [{message_type}]: {e}")
        return False


async def send_survey_creation_progress(agent: "BaseSurveyAgent", survey_data: CompleteSurveyData) -> bool:
    """Send progressive survey creation updates."""
    if not agent._room:
        return False
    return await _send_update(agent._room, "survey_creation_progress", asdict(survey_data))


async def send_survey_creation_completion(agent: "BaseSurveyAgent") -> bool:
    """Send survey creation completion signal."""
    if not agent._room:
        return False
    return await _send_update(
        agent._room,
        "survey_creation_completion",
        {"message": "Survey creation completed.", "timestamp": int(time.time() * 1000)},
    )


async def send_survey_execution_completion(agent: "BaseSurveyAgent", summary: SurveySummaries) -> bool:
    """Send survey execution completion with summary."""
    if not agent._room:
        return False
    return await _send_update(
        agent._room,
        "survey_execution_completion",
        {
            "survey_summary": asdict(summary),
            "message": "Survey execution completed.",
            "timestamp": int(time.time() * 1000),
        },
    )
