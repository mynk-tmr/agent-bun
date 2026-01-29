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
from .generators import generate_survey_questions

if TYPE_CHECKING:
    from ..agents.base import BaseSurveyAgent

logger = logging.getLogger("tasks.alicent")

INSTRUCTIONS = """You are Alicent, a friendly voice assistant that helps create surveys.

# Output rules

You are interacting via voice. Your responses go directly to text-to-speech.
- Respond in plain text only.
- NEVER output function calls, XML tags, JSON, or code in your response.
- NEVER write <function>, </function>, or similar tags.
- Keep replies to ONE or TWO short sentences maximum.
- Spell out numbers naturally.

# Goal

Help the user create a survey by collecting ALL of the following:
1. What the survey is about (required)
2. What topics to cover (required)
3. What specific questions they want to ask (required - suggest examples and ask for input)
4. Whether responses should be anonymous (required - ask explicitly)
5. How long it should take (optional)

# Conversation flow

1. Greet briefly and ask what survey they want to create
2. Ask what topics they want to cover
3. Based on their topics, suggest two or three example questions and ask if they want those or have other questions in mind
4. Ask: "Should responses be anonymous?"
5. Ask how long the survey should take
6. Only AFTER collecting all info above, call save_survey tool
7. Confirm it's ready and say goodbye

# Tools

- Collect ALL required info through conversation BEFORE calling any tool.
- DO NOT call save_survey until you have asked about questions AND anonymity.
- Call tools using the tool calling mechanism, NOT by writing function tags in text.

# Example

You: "Hi, I'm Alicent! What survey would you like to create?"
User: "Customer feedback for my bakery"
You: "Nice! What topics should we cover?"
User: "Product quality and service"
You: "For those topics, I could ask things like 'How would you rate our pastries?' or 'Was our staff helpful?' Want those, or do you have specific questions?"
User: "Those sound good, also ask about wait times"
You: "Got it. Should responses be anonymous?"
User: "Yes"
You: "And how long should this take, quick or more detailed?"
User: "Quick, maybe three minutes"
You: [call save_survey] "Your bakery feedback survey is ready. Goodbye!"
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
        - tone: "friendly" (default), "formal", "casual", or "professional"
        - multiple_attempts: true if same person can retake

        ONLY call this AFTER you have:
        1. Asked about topics
        2. Suggested example questions and confirmed with user
        3. Asked if survey should be anonymous
        4. Asked about duration

        DO NOT call if you haven't asked about anonymity yet.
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
        return f"Done. Tell the user their {self._data.survey_title} survey is ready with {len(self._data.questions)} questions, then say goodbye warmly."
