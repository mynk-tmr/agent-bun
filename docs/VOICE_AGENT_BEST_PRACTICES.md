# Voice Agent Prompt Engineering & Context Management

Research findings and best practices for building effective voice AI agents with LiveKit.

## Table of Contents
- [Key Principles](#key-principles)
- [Prompt Structure](#prompt-structure)
- [Tool Calling Best Practices](#tool-calling-best-practices)
- [Context Management](#context-management)
- [Common Pitfalls](#common-pitfalls)
- [Sources](#sources)

---

## Key Principles

### 1. Voice Agents Are Different from Text Agents

When using an STT-LLM-TTS pipeline, the LLM has no built-in understanding that it's in a voice context. You must explicitly tell it:

```markdown
# Output rules
You are interacting with the user via voice. Your responses will be spoken aloud.
- Respond in plain text only. No markdown, lists, bullet points, or formatting.
- Keep replies to one or two sentences maximum.
- Spell out numbers naturally ("five minutes" not "5 min").
```

### 2. Conciseness is Critical

Users are not patient with long monologues in voice interfaces. Target:
- 1-3 sentences per response
- One question at a time
- No bullet points or lists (they sound terrible when spoken)

### 3. Tool Calls Should Be Explicit, Not Implicit

LLMs often struggle to determine when to call tools based solely on tool descriptions. Always specify:
- Exact conditions for tool usage
- What user input should trigger the tool
- What should NOT trigger the tool

---

## Prompt Structure

Based on LiveKit's official prompting guide, structure prompts with these sections:

### Identity
```markdown
You are Alicent, a warm and helpful survey creation assistant.
```

### Output Rules
```markdown
# Output rules
You are interacting via voice. Your responses will be spoken aloud.
- Respond in plain text only. No markdown, lists, bullet points, or formatting.
- Keep replies to one or two sentences maximum.
- Ask one question at a time, then wait for the answer.
- Spell out numbers naturally.
```

### Tool Usage
```markdown
# Tool usage
- Only save information AFTER the user clearly provides it.
- If the user asks a question or seems confused, answer them first - do not call any tool.
- Never mention tools, functions, or technical details to the user.
```

### Conversation Style
```markdown
# Conversation style
- Be concise but warm, like chatting with a helpful friend.
- Acknowledge what the user said briefly before asking the next question.
- Stay focused on the survey they're creating - all examples should relate to their topic.
```

### Context (Dynamic)
```markdown
# Current context
Survey: {title}
Topics: {topics}
Duration: {duration}
```

---

## Tool Calling Best Practices

### 1. Be Descriptive and Contextual

**Bad:**
```python
"""Save the survey duration."""
```

**Good:**
```python
"""Save duration. Call ONLY when user gives a time like '5 minutes'.
DO NOT call if they mention topics or other info."""
```

### 2. Specify When NOT to Call

Every tool description should include:
- What triggers calling this tool
- What should NOT trigger it
- What to do if the user asks for clarification

### 3. Use Parameter Constraints

```python
from typing import Annotated
from pydantic import Field

@function_tool
async def update_tone(
    self,
    ctx: RunContext,
    tone: Annotated[str, Field(json_schema_extra={"enum": ["friendly", "formal", "casual"]})]
) -> str:
    """Save tone preference."""
```

### 4. Return Meaningful Acknowledgments

Tools should return guidance for the LLM's next action:

```python
TOOL_ACK = "Saved. Acknowledge briefly and ask the next question."
ALREADY_DONE = "Already saved. Continue to the next step."
```

---

## Context Management

### The Problem

Each task operates in isolation. When asking about "tone", the LLM doesn't know:
- The survey is about ice cream
- Topics include "toppings" and "dietary restrictions"
- Duration is 5 minutes

This causes the agent to give generic, irrelevant examples.

### The Solution: Accumulated Context

Pass full context to each task instruction:

```python
class CollectToneTask(AgentTask[list[str]]):
    def __init__(self, survey_title: str, topics: list[str], is_retry: bool = False):
        topics_str = ", ".join(topics) if topics else "general"
        super().__init__(
            instructions=f"Survey about: {survey_title} (topics: {topics_str}). "
                        f"Ask what tone they prefer - friendly, formal, casual, or professional."
        )
```

### State Management Pattern

Use userdata to maintain state across the entire conversation:

```python
@dataclass
class SurveyData:
    title: str = ""
    duration: str = ""
    topics: list[str] = field(default_factory=list)
    tone: str = ""

session = AgentSession[SurveyData](
    userdata=SurveyData(),
    ...
)
```

### Context Injection

For complex workflows, inject context dynamically:

```python
async def _inject_context(self, agent, context_message: str):
    ctx_copy = agent.chat_ctx.copy()
    ctx_copy.add_message(role="system", content=context_message)
    await agent.update_chat_ctx(ctx_copy)
```

---

## Common Pitfalls

### 1. Wrong Tool Calls

**Symptom:** Agent calls duration tool when user mentions topics.

**Cause:** Tool descriptions are too vague; LLM can't distinguish between inputs.

**Fix:** Add explicit "DO NOT call if..." guidance to every tool.

### 2. Verbose Responses

**Symptom:** Agent gives paragraph-long responses with bullet points.

**Cause:** Missing explicit output formatting rules.

**Fix:** Add "You are interacting via voice" and "No markdown, lists, bullet points."

### 3. Generic Examples

**Symptom:** Agent mentions "products" or "services" when survey is about ice cream.

**Cause:** Task doesn't receive full context about the survey.

**Fix:** Pass accumulated data (title, topics, duration) to each task's instructions.

### 4. Leaking Internal Details

**Symptom:** Agent says "Let me call the update_survey_tone function."

**Cause:** Missing guardrail in system prompt.

**Fix:** Add "Never mention tools, functions, or technical details to the user."

### 5. Double Tool Execution

**Symptom:** `RuntimeError: Task is already done`

**Cause:** LLM calls the same tool multiple times in parallel.

**Fix:** Wrap `task.complete()` in try/except:

```python
def _safe_complete(task: AgentTask, value) -> str:
    try:
        task.complete(value)
        return TOOL_ACK
    except RuntimeError:
        return ALREADY_DONE
```

---

## Model Selection

Different LLMs have varying capabilities for tool calling:

| Model | Tool Calling | Instruction Following | Notes |
|-------|--------------|----------------------|-------|
| GPT-4o | Excellent | Excellent | Best overall but expensive |
| Llama 3.3 70B | Good | Moderate | May leak tool names |
| GPT-OSS-120B (Groq) | Good | Good | Good balance |
| Llama 4 Scout | Unknown | Unknown | Preview, newer |

For voice agents, prioritize:
1. Instruction following (conciseness, no markdown)
2. Tool calling accuracy
3. Latency (affects conversation flow)

---

## Sources

- [LiveKit Prompting Guide](https://docs.livekit.io/agents/start/prompting/)
- [Retell AI Prompt Engineering Guide](https://docs.retellai.com/build/prompt-engineering-guide)
- [Function Calling in AI Agents](https://www.promptingguide.ai/agents/function-calling)
- [OpenAI Prompt Engineering](https://platform.openai.com/docs/guides/prompt-engineering)
- [Voice Agent Design Best Practices - Google Cloud](https://cloud.google.com/dialogflow/cx/docs/concept/voice-agent-design)
- [AssemblyAI Voice Agent Best Practices](https://www.assemblyai.com/docs/voice-agent-best-practices)
- [Optimizing Tool Calling - Paragon](https://www.useparagon.com/learn/rag-best-practices-optimizing-tool-calling/)
- [LiveKit Doheny Surf Desk Example](https://github.com/livekit-examples/python-agents-examples/tree/main/complex-agents/doheny-surf-desk)
