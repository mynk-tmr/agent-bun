"""Survey data models for creation and execution."""

import time
import uuid
from dataclasses import dataclass, field


@dataclass
class SurveyQuestion:
    """Represents a single survey question."""

    question_id: str
    question_text: str
    question_purpose: str
    next_question_id: str = ""


@dataclass
class CompleteSurveyData:
    """Complete survey data collected during creation workflow."""

    survey_title: str = ""
    estimated_duration: str = ""
    topics: list[str] = field(default_factory=list)
    is_anonymous: bool = False
    allows_multiple_attempts: bool = False
    survey_tones: list[str] = field(default_factory=list)
    survey_style: str = "pulse"
    questions: list[SurveyQuestion] = field(default_factory=list)
    first_question_id: str = ""
    survey_template_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_timestamp: int = field(default_factory=lambda: int(time.time() * 1000))
    is_complete: bool = False


@dataclass
class Summary:
    """A single summary item from survey execution."""

    head: str
    details: list[str]


@dataclass
class SurveySummaries:
    """Collection of summaries from survey execution."""

    results: list[Summary]

    @classmethod
    def default(cls, message: str = "Survey completed") -> "SurveySummaries":
        """Create a default summary for fallback cases."""
        return cls(results=[Summary(head="Survey Completed", details=[message])])
