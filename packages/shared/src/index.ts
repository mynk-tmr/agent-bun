export interface SessionMetadata {
    session_type: "survey_creation" | "survey_test";
    template?: SurveyTemplate;
}

export interface SurveyTemplate {
    title: string;
    topics: string[];
    questions: Question[];
}

export interface Question {
    question_id: string;
    question_text: string;
    question_purpose: string;
    next_question_id: string;
}
