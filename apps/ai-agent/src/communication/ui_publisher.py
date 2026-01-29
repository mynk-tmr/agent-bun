"""UI Publisher for sending real-time updates to frontend via LiveKit data packets."""

import json
import logging
import time
from typing import Any, Protocol

from ..models.survey import CompleteSurveyData, SurveySummaries

logger = logging.getLogger("communication.ui_publisher")

# Topic for UI rendering updates
UI_RENDER_TOPIC = "ui_render"


class RoomProvider(Protocol):
    """Protocol for objects that provide a room reference."""

    _room: Any


class UIPublisher:
    """Publishes UI updates via LiveKit data channel."""

    def __init__(self, room: Any) -> None:
        """Initialize publisher with room reference.

        Args:
            room: LiveKit room instance with local_participant
        """
        self._room = room

    async def send_update(self, message_type: str, data: dict[str, Any]) -> bool:
        """Send UI update to connected clients.

        Args:
            message_type: Type of message for frontend routing
            data: Payload data to send

        Returns:
            True if sent successfully, False otherwise
        """
        try:
            message = {
                "message_type": message_type,
                "data": data,
            }
            json_payload = json.dumps(message)

            logger.info(f"Sending UI update [{message_type}]")

            if (
                self._room
                and hasattr(self._room, "local_participant")
                and self._room.local_participant
            ):
                await self._room.local_participant.publish_data(
                    payload=json_payload,
                    topic=UI_RENDER_TOPIC,
                )
                logger.info(f"UI update [{message_type}] sent successfully")
                return True
            else:
                logger.warning(
                    f"Room disconnected, cannot send UI update [{message_type}]"
                )
                return False

        except Exception as e:
            logger.error(f"Failed to send UI update [{message_type}]: {e}", exc_info=True)
            return False


async def send_survey_creation_progress(
    agent: RoomProvider, survey_data: CompleteSurveyData
) -> bool:
    """Send progressive survey creation updates to the frontend.

    Args:
        agent: Agent instance with room reference
        survey_data: Current state of survey data

    Returns:
        True if sent successfully, False otherwise
    """
    if not agent._room:
        logger.warning("No room reference, cannot send progress update")
        return False

    publisher = UIPublisher(agent._room)
    return await publisher.send_update(
        "survey_creation_progress",
        survey_data.to_dict(),
    )


async def send_survey_creation_completion(agent: RoomProvider) -> bool:
    """Send survey creation completion signal to the frontend.

    Args:
        agent: Agent instance with room reference

    Returns:
        True if sent successfully, False otherwise
    """
    if not agent._room:
        logger.warning("No room reference, cannot send completion update")
        return False

    publisher = UIPublisher(agent._room)
    return await publisher.send_update(
        "survey_creation_completion",
        {
            "message": "Survey creation completed. You may now end the call.",
            "timestamp": int(time.time() * 1000),
        },
    )


async def send_survey_execution_completion(
    agent: RoomProvider, survey_summary: SurveySummaries
) -> bool:
    """Send survey execution completion with summary to the frontend.

    Args:
        agent: Agent instance with room reference
        survey_summary: Summary of survey execution results

    Returns:
        True if sent successfully, False otherwise
    """
    if not agent._room:
        logger.warning("No room reference, cannot send execution completion")
        return False

    publisher = UIPublisher(agent._room)
    return await publisher.send_update(
        "survey_execution_completion",
        {
            "survey_summary": survey_summary.to_dict(),
            "message": "Survey execution completed. You may now end the call.",
            "timestamp": int(time.time() * 1000),
        },
    )
