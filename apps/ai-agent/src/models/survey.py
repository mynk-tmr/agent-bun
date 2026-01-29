"""Survey data models for creation and execution."""

import time
import uuid
from dataclasses import dataclass, field
from typing import Any


@dataclass
class SurveyQuestion:
    """Represents a single survey question."""

    question_id: str
    question_text: str
    question_purpose: str
    next_question_id: str  # Empty string for last question

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "question_id": self.question_id,
            "question_text": self.question_text,
            "question_purpose": self.question_purpose,
            "next_question_id": self.next_question_id,
        }


@dataclass
class SurveyQuestionsResult:
    """Collection of generated survey questions."""

    questions: list[SurveyQuestion]
    first_question_id: str

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "questions": [q.to_dict() for q in self.questions],
            "first_question_id": self.first_question_id,
        }


@dataclass
class CompleteSurveyData:
    """Complete survey data collected during creation workflow."""

    survey_title: str
    estimated_duration: str
    topics: list[str]
    is_anonymous: bool
    allows_multiple_attempts: bool
    survey_tones: list[str]
    survey_style: str
    questions_result: SurveyQuestionsResult | None
    survey_template_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_timestamp: int = field(default_factory=lambda: int(time.time() * 1000))
    is_complete: bool = False

    @classmethod
    def create_empty(cls) -> "CompleteSurveyData":
        """Create an empty survey data object with defaults."""
        return cls(
            survey_title="",
            estimated_duration="",
            topics=[],
            is_anonymous=False,
            allows_multiple_attempts=False,
            survey_tones=[],
            survey_style="pulse",
            questions_result=None,
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "survey_title": self.survey_title,
            "estimated_duration": self.estimated_duration,
            "topics": self.topics,
            "is_anonymous": self.is_anonymous,
            "allows_multiple_attempts": self.allows_multiple_attempts,
            "survey_tones": self.survey_tones,
            "survey_style": self.survey_style,
            "questions": (
                [q.to_dict() for q in self.questions_result.questions]
                if self.questions_result
                else []
            ),
            "survey_template_id": self.survey_template_id,
            "created_timestamp": self.created_timestamp,
            "is_complete": self.is_complete,
        }


@dataclass
class Summary:
    """A single summary item from survey execution."""

    head: str
    details: list[str]

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "head": self.head,
            "details": self.details,
        }


@dataclass
class SurveySummaries:
    """Collection of summaries from survey execution."""

    results: list[Summary]

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "summaries": [s.to_dict() for s in self.results],
        }
