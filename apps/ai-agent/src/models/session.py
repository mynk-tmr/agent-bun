"""Session metadata models for agent routing."""

import json
from dataclasses import dataclass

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
    def from_dict(cls, data: dict) -> "SurveyTemplate":
        questions = [
            SurveyQuestion(
                question_id=q["question_id"],
                question_text=q["question_text"],
                question_purpose=q["question_purpose"],
                next_question_id=q.get("next_question_id", ""),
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


@dataclass
class SessionMetadata:
    """Metadata passed during agent dispatch for routing."""

    session_type: str = "survey_creation"
    template: SurveyTemplate | None = None

    @classmethod
    def from_json_string(cls, json_string: str) -> "SessionMetadata":
        if not json_string:
            return cls()
        try:
            data = json.loads(json_string)
            template = SurveyTemplate.from_dict(data["template"]) if data.get("template") else None
            return cls(session_type=data.get("session_type", "survey_creation"), template=template)
        except json.JSONDecodeError:
            return cls()

    def is_survey_creation(self) -> bool:
        return self.session_type == "survey_creation"

    def is_survey_test(self) -> bool:
        return self.session_type == "survey_test"
