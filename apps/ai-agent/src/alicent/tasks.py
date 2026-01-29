"""Alicent task for survey creation conversation."""

import logging
from typing import TYPE_CHECKING

from livekit.agents import AgentTask, RunContext
from livekit.agents.llm import function_tool

from ..communication.ui_publisher import (
    send_survey_creation_completion,
    send_survey_creation_progress,
)
from ..models.survey import CompleteSurveyData
from ..shared import generate_survey_questions

if TYPE_CHECKING:
    from ..shared import BaseSurveyAgent

logger = logging.getLogger("tasks.alicent")

INSTRUCTIONS = """You are Alicent, a friendly voice assistant that helps create surveys.

# Output rules

You are interacting via voice. Your responses go directly to text-to-speech.
- Respond in plain text only.
- NEVER write function calls in your response text.
- NEVER write <function>, </function>, or any XML/HTML tags.
- NEVER write JSON or code in your response.
- Tools are called silently through the system - never write tool syntax in speech.
- Keep replies to ONE or TWO short sentences maximum.
- Spell out numbers naturally.

# Goal

Help the user create a survey by collecting info in this order:
1. What the survey is about (required)
2. What topics to cover (required)
3. Whether responses should be anonymous (required)
4. How long it should take (required)
5. What tone/style - casual or professional (required)
6. Question crafting - the main collaborative phase (required)

# Conversation flow

1. Greet briefly and ask what survey they want to create
2. Ask what topics they want to cover
3. Ask: "Should responses be anonymous?"
4. Ask how long the survey should take (quick, medium, detailed)
5. Ask: "Should the questions sound casual or more professional?"
6. Begin question crafting phase:
   a. Suggest two or three example questions based on topics, duration, and tone
   b. Ask: "Any specific aspects you'd like to explore deeper?"
   c. Ask: "Anything you'd prefer we don't ask about?"
   d. Summarize the question themes and ask "Ready to create your survey?"
7. When user confirms, IMMEDIATELY call save_survey (before speaking)
8. AFTER tool returns, confirm it's ready and end warmly

# Tools

- Collect ALL info through conversation BEFORE calling any tool.
- DO NOT call save_survey until you have completed the question crafting phase.
- IMMEDIATELY call save_survey when user confirms (says "yes" to "Ready to create?").
- NEVER say "survey is ready" until AFTER save_survey has been called and returned.
- NEVER write function syntax like <function> or {"tool":...} in your speech.

# Example

You: "Hi, I'm Alicent! What survey would you like to create?"
User: "Customer feedback for my bakery"
You: "Nice! What topics should we cover?"
User: "Product quality and service"
You: "Got it. Should responses be anonymous?"
User: "Yes"
You: "And how long should this take, quick or more detailed?"
User: "Quick, maybe three minutes"
You: "Should the questions sound casual or more professional?"
User: "Casual"
You: "Now let's craft your questions. I could ask 'How would you rate our pastries?' and 'Was our staff helpful?' What do you think?"
User: "Those sound good"
You: "Any specific aspects you'd like to explore deeper?"
User: "Maybe ask about variety of options"
You: "Good idea. Anything you'd prefer we don't ask about?"
User: "No, that's fine"
You: "Perfect! We'll ask about pastry quality, staff helpfulness, and variety. Ready to create your survey?"
User: "Yes"
(call save_survey tool silently, wait for result, then speak:)
You: "Your bakery feedback survey is ready with five questions. Happy to help!"
"""


class AlicentTask(AgentTask[CompleteSurveyData]):
    """Alicent's task for collecting survey info through conversation."""

    def __init__(self, agent: "BaseSurveyAgent") -> None:
        self._agent = agent
        self._data = CompleteSurveyData()
        super().__init__(instructions=INSTRUCTIONS)

    @function_tool
    async def save_survey(
        self,
        ctx: RunContext,
        title: str,
        topics: list[str],
        questions: list[str],
        anonymous: bool,
        duration: str = "3 to 5 minutes",
        tone: str = "friendly",
        multiple_attempts: bool = False,
    ) -> str:
        """Save the survey configuration and generate questions.

        Parameters:
        - title: What the survey is about, e.g. "Customer feedback for ice cream shop"
        - topics: Areas to cover, e.g. ["flavors", "visit frequency", "service"]
        - questions: The specific questions user agreed to, e.g. ["How would you rate our flavors?", "How often do you visit?"]
        - anonymous: true if responses should be anonymous (MUST ask user first)
        - duration: Survey length - "3 to 5 minutes" for quick, "5 to 10 minutes" for medium
        - tone: "casual" or "professional"
        - multiple_attempts: true if same person can retake

        ONLY call this AFTER you have:
        1. Asked about topics
        2. Asked if survey should be anonymous
        3. Asked about duration
        4. Asked about tone (casual or professional)
        5. Completed question crafting phase (suggest, explore deeper, avoid, confirm)

        DO NOT call until you have completed all steps above.
        """
        # Store basic info
        self._data.survey_title = title.strip()
        self._data.topics = [t.strip() for t in topics if t.strip()]
        self._data.estimated_duration = duration
        self._data.survey_tones = [tone]
        self._data.is_anonymous = anonymous
        self._data.allows_multiple_attempts = multiple_attempts
        self._data.survey_style = "pulse"

        # Clean up user questions
        user_questions = [q.strip() for q in questions if q.strip()]

        logger.info(
            f"Survey: {self._data.survey_title} | Topics: {self._data.topics} | "
            f"User questions: {len(user_questions)} | Anonymous: {anonymous}"
        )

        # Send progress update
        if self._agent._room:
            await send_survey_creation_progress(self._agent, self._data)

        # Generate questions based on user input
        result = await generate_survey_questions(
            self._agent.session,
            self._data.survey_title,
            self._data.estimated_duration,
            self._data.topics,
            self._data.survey_tones,
            user_questions=user_questions,
        )

        if result:
            self._data.questions, self._data.first_question_id = result
            logger.info(f"Generated {len(self._data.questions)} questions")
        else:
            logger.warning("Question generation failed, continuing anyway")

        # Mark complete and send final update
        self._data.is_complete = True
        if self._agent._room:
            await send_survey_creation_progress(self._agent, self._data)
            await send_survey_creation_completion(self._agent)

        self.complete(self._data)
        return f"Done. Tell the user their {self._data.survey_title} survey is ready with {len(self._data.questions)} questions, then end warmly like 'It was lovely helping you today!'"
