"""Session metadata models for agent routing."""

import json
from dataclasses import dataclass
from typing import Any

from .survey import SurveyQuestion


@dataclass
class SurveyTemplate:
    """Template for survey execution containing questions and metadata."""

    title: str
    estimated_duration: str
    topics: list[str]
    is_anonymous: bool
    allows_multiple_attempts: bool
    tones: list[str]
    style: str
    questions: list[SurveyQuestion]
    first_question_id: str
    template_id: str

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SurveyTemplate":
        """Create template from dictionary."""
        questions = [
            SurveyQuestion(
                question_id=q["question_id"],
                question_text=q["question_text"],
                question_purpose=q["question_purpose"],
                next_question_id=q["next_question_id"],
            )
            for q in data.get("questions", [])
        ]
        return cls(
            title=data.get("title", ""),
            estimated_duration=data.get("estimated_duration", ""),
            topics=data.get("topics", []),
            is_anonymous=data.get("is_anonymous", False),
            allows_multiple_attempts=data.get("allows_multiple_attempts", False),
            tones=data.get("tones", []),
            style=data.get("style", "pulse"),
            questions=questions,
            first_question_id=data.get("first_question_id", ""),
            template_id=data.get("template_id", ""),
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "title": self.title,
            "estimated_duration": self.estimated_duration,
            "topics": self.topics,
            "is_anonymous": self.is_anonymous,
            "allows_multiple_attempts": self.allows_multiple_attempts,
            "tones": self.tones,
            "style": self.style,
            "questions": [q.to_dict() for q in self.questions],
            "first_question_id": self.first_question_id,
            "template_id": self.template_id,
        }


@dataclass
class SessionMetadata:
    """Metadata passed during agent dispatch for routing."""

    session_type: str  # "survey_creation" or "survey_test"
    template: SurveyTemplate | None = None

    @classmethod
    def from_json_string(cls, json_string: str) -> "SessionMetadata":
        """Parse session metadata from JSON string."""
        if not json_string:
            return cls(session_type="survey_creation")

        try:
            data = json.loads(json_string)
            template = None
            if data.get("template"):
                template = SurveyTemplate.from_dict(data["template"])
            return cls(
                session_type=data.get("session_type", "survey_creation"),
                template=template,
            )
        except json.JSONDecodeError:
            return cls(session_type="survey_creation")

    def is_survey_creation(self) -> bool:
        """Check if this is a survey creation session."""
        return self.session_type == "survey_creation"

    def is_survey_test(self) -> bool:
        """Check if this is a survey test/execution session."""
        return self.session_type == "survey_test"

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "session_type": self.session_type,
            "template": self.template.to_dict() if self.template else None,
        }
