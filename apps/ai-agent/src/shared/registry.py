"""Agent registry for dynamic agent creation based on session type."""

import logging
from collections.abc import Callable

from ..alicent import AlicentAgent
from ..lily import LilyAgent
from ..models.session import SessionMetadata
from .base import BaseSurveyAgent

logger = logging.getLogger("agents.registry")

AgentFactory = Callable[[SessionMetadata], BaseSurveyAgent]

DEFAULT_SESSION_TYPE = "survey_creation"


def _create_alicent_agent(_: SessionMetadata) -> BaseSurveyAgent:
    return AlicentAgent()


def _create_lily_agent(metadata: SessionMetadata) -> BaseSurveyAgent:
    if not metadata.template:
        logger.warning("Survey run requested without template, falling back to creation")
        return AlicentAgent()
    return LilyAgent(template=metadata.template)


AGENT_REGISTRY: dict[str, AgentFactory] = {
    "survey_creation": _create_alicent_agent,
    "survey_run": _create_lily_agent,
}


def create_agent(metadata: SessionMetadata) -> BaseSurveyAgent:
    """Create agent based on session type from registry."""
    session_type = metadata.session_type or DEFAULT_SESSION_TYPE
    factory = AGENT_REGISTRY.get(session_type)

    if not factory:
        logger.warning(f"Unknown session type '{session_type}', defaulting to survey_creation")
        factory = AGENT_REGISTRY[DEFAULT_SESSION_TYPE]

    return factory(metadata)
