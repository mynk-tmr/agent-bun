"""Agent registry for dynamic agent creation based on session type."""

import logging
from collections.abc import Callable

from ..models.session import SessionMetadata
from .base import BaseSurveyAgent
from .frontdesk import FrontdeskAgent
from .survey_execution import SurveyExecutionAgent

logger = logging.getLogger("agents.registry")

AgentFactory = Callable[[SessionMetadata], BaseSurveyAgent]

DEFAULT_SESSION_TYPE = "survey_creation"


def _create_frontdesk_agent(_: SessionMetadata) -> BaseSurveyAgent:
    return FrontdeskAgent()


def _create_survey_execution_agent(metadata: SessionMetadata) -> BaseSurveyAgent:
    if not metadata.template:
        logger.warning("Survey test requested without template, falling back to creation")
        return FrontdeskAgent()
    return SurveyExecutionAgent(template=metadata.template)


AGENT_REGISTRY: dict[str, AgentFactory] = {
    "survey_creation": _create_frontdesk_agent,
    "survey_test": _create_survey_execution_agent,
}


def create_agent(metadata: SessionMetadata) -> BaseSurveyAgent:
    """Create agent based on session type from registry."""
    session_type = metadata.session_type or DEFAULT_SESSION_TYPE
    factory = AGENT_REGISTRY.get(session_type)

    if not factory:
        logger.warning(f"Unknown session type '{session_type}', defaulting to survey_creation")
        factory = AGENT_REGISTRY[DEFAULT_SESSION_TYPE]

    return factory(metadata)
