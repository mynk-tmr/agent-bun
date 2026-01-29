export interface SurveyQuestion {
    question_id: string;
    question_text: string;
    question_purpose: string;
    next_question_id?: string;
}

export interface SurveyTemplate {
    title: string;
    estimated_duration: string;
    topics: string[];
    is_anonymous: boolean;
    allows_multiple_attempts: boolean;
    tones: string[];
    style: string;
    questions: SurveyQuestion[];
    first_question_id: string;
    template_id: string;
}

export interface SessionMetadata {
    session_type: string;
    template?: SurveyTemplate;
}

export interface CompleteSurveyData {
    survey_title?: string;
    estimated_duration?: string;
    topics?: string[];
    is_anonymous?: boolean;
    allows_multiple_attempts?: boolean;
    survey_tones?: string[];
    survey_style?: string;
    questions?: SurveyQuestion[];
    first_question_id?: string;
    survey_template_id?: string;
    created_timestamp?: number;
    is_complete?: boolean;
}

export interface Summary {
    head: string;
    details: string[];
}

export interface SurveySummaries {
    results: Summary[];
}
