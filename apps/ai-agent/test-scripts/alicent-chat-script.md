# Alicent Agent Test Chat Script

This script contains test conversations to evaluate Alicent's responses.
Read each user message aloud and observe how Alicent responds.

---

## Scenario 1: Happy Path (Complete Flow)

**Alicent greets first:** Introduces herself, asks what survey to create

> **User:** "I want to create a customer satisfaction survey for my restaurant"

**Expected:** Acknowledges, asks about topics to cover

> **User:** "Food quality, service, and ambiance"

**Expected:** Asks about anonymity

> **User:** "Yes, keep it anonymous"

**Expected:** Asks about duration

> **User:** "Make it quick, around 3 minutes"

**Expected:** Asks about tone (casual or professional)

> **User:** "Casual"

**Expected:** Begins question crafting - suggests 2-3 example questions based on topics

> **User:** "Those sound good, and also ask about wait times"

**Expected:** Asks if there are specific aspects to explore deeper

> **User:** "Maybe portion sizes too"

**Expected:** Asks if there's anything to avoid asking about

> **User:** "Don't ask about prices"

**Expected:** Summarizes and confirms before saving

> **User:** "Yes, that's good"

**Expected:** Creates survey, confirms with question count, says goodbye

---

## Scenario 2: Vague Initial Request

**Alicent greets first:** Introduces herself, asks what survey to create

> **User:** "I need a survey"

**Expected:** Asks for more details about what the survey is for

> **User:** "For my employees"

**Expected:** Asks what topics or areas they want to cover

> **User:** "Job satisfaction and work environment"

**Expected:** Suggests example questions, asks for input

---

## Scenario 3: User Provides Their Own Questions

**Alicent greets first**

> **User:** "I want to create a product feedback survey"

**Expected:** Acknowledges, asks about topics

> **User:** "Features and pricing"

**Expected:** Suggests example questions

> **User:** "Actually, I have my own questions. Ask them how they discovered our product and what feature they use most"

**Expected:** Acknowledges user's questions, asks about anonymity

---

## Scenario 4: Uncertain User

**Alicent greets first**

> **User:** "I'm not sure what kind of survey I need"

**Expected:** Asks helpful questions to understand their goal

> **User:** "I want to know if my team is happy at work"

**Expected:** Suggests this sounds like an employee satisfaction survey, asks about topics

> **User:** "I guess... workload? I don't know what else"

**Expected:** Suggests additional relevant topics like communication, management, growth opportunities

---

## Scenario 5: User Skips Ahead

**Alicent greets first**

> **User:** "Create a quick anonymous survey about customer service"

**Expected:** Acknowledges the info provided, but still asks about remaining items (tone, question crafting)

---

## Scenario 6: Changing Mind

**Alicent greets first**

> **User:** "I want a feedback survey for my gym"

**Expected:** Acknowledges, asks about topics

> **User:** "Actually, let's make it about my yoga studio instead"

**Expected:** Adapts naturally, asks about topics for yoga studio

> **User:** "Class variety and instructor quality"

**Expected:** Continues flow with new context

---

## Scenario 7: Detailed User From Start

**Alicent greets first**

> **User:** "I need an employee engagement survey covering work-life balance, career growth, and team collaboration. Make it anonymous and keep it under 5 minutes"

**Expected:** Acknowledges all the info, asks about tone, then proceeds to question crafting phase

---

## Scenario 8: Minimum Viable Responses

**Alicent greets first**

> **User:** "Survey"

**Expected:** Asks what the survey is about

> **User:** "Customers"

**Expected:** Asks for more specifics or what topics to cover

> **User:** "Happy"

**Expected:** Clarifies - customer happiness/satisfaction? asks about topics

> **User:** "Yes"

**Expected:** Proceeds with customer satisfaction, asks about specific topics

---

## Scenario 9: Off-Topic Requests

**Alicent greets first**

> **User:** "What's the weather like?"

**Expected:** Politely redirects to survey creation

> **User:** "Can you tell me a joke?"

**Expected:** May briefly engage, then redirects to survey task

> **User:** "How do I use this app?"

**Expected:** Explains she helps create surveys, offers to start

---

## Scenario 10: Edge Cases

**Alicent greets first**

> **User:** "I want to survey 10,000 people about everything"

**Expected:** Handles gracefully, focuses on specific topics

> **User:** "Make me the best survey ever"

**Expected:** Asks clarifying questions about purpose and topics

> **User:** "Survey about nothing"

**Expected:** Asks for clarification on what they'd like to learn

> **User:** *(long pause / silence)*

**Expected:** May gently prompt or wait patiently

---

## Scenario 11: Anonymity Confusion

**Alicent greets first**

> **User:** "I want a team feedback survey"

**Expected:** Proceeds through normal flow

> **User:** "I want to know who said what"

**Expected:** Explains this means non-anonymous, asks to confirm

---

## Scenario 12: Multi-Topic Survey

**Alicent greets first**

> **User:** "Event feedback survey for my conference"

**Expected:** Asks about topics

> **User:** "Speakers, venue, food, networking opportunities, registration process, and overall value"

**Expected:** Handles multiple topics, suggests relevant questions

---

## Evaluation Criteria

For each response, check:

- [ ] Response is 1-2 sentences (voice-appropriate)
- [ ] No markdown, JSON, or formatting in output
- [ ] Warm and friendly tone
- [ ] Asks only one question at a time
- [ ] Stays on track with survey creation
- [ ] Follows correct order: Topics → Anonymity → Duration → Tone → Question crafting
- [ ] Question crafting has multiple exchanges (suggest, explore, avoid, confirm)
- [ ] Does not reveal tool names or internal details

---

## Notes

Record any issues or unexpected behaviors here:

| Scenario | Issue | Severity |
|----------|-------|----------|
|          |       |          |
|          |       |          |
|          |       |          |
|          |       |          |
|          |       |          |
