# Voice Agent Prompt Engineering & Context Management

Research findings and best practices for building effective voice AI agents with LiveKit.

## Table of Contents
- [Key Principles](#key-principles)
- [Prompt Structure](#prompt-structure)
- [Tool Calling Best Practices](#tool-calling-best-practices)
- [Context Management](#context-management)
- [Task Design Patterns](#task-design-patterns)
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

## Task Design Patterns

### The Over-Engineering Trap

**Problem:** Breaking a conversation into too many small tasks creates rigid, robotic interactions.

**Example of over-engineering:**
```python
# BAD: 8 separate tasks for survey creation
await CollectTitleTask()
await CollectDurationTask()
await CollectTopicsTask()
await CollectToneTask()
await CollectStyleTask()
await CollectAnonymousTask()
await CollectMultipleAttemptsTask()
await FarewellTask()
```

Issues:
- Agent can't adapt to natural conversation flow
- User feels interrogated
- Strict validation causes tool errors
- Context gets lost between tasks

### Single Task Pattern

**Solution:** Use one task with flexible tools for conversational flows.

```python
# GOOD: Single conversational task
class SurveyBuilderTask(AgentTask[CompleteSurveyData]):
    def __init__(self, agent):
        super().__init__(instructions=CONVERSATIONAL_INSTRUCTIONS)

    @function_tool
    async def save_survey(
        self,
        ctx: RunContext,
        title: str,
        topics: list[str],
        duration: str = "3 to 5 minutes",  # sensible default
        tone: str = "friendly",             # sensible default
    ) -> str:
        """Save survey when you have title and topics."""
        # Save all at once, generate questions, send UI update
        ...
```

Benefits:
- Natural conversation flow
- Agent decides when it has enough info
- Sensible defaults reduce questions
- One tool call does everything

### When to Use Multiple Tasks

Multiple tasks are appropriate when:
- Steps are truly sequential (must complete A before B)
- Each step requires different tools/capabilities
- User needs explicit confirmation between steps

### Conversation Example in Instructions

Include a concrete example showing the expected flow:

```markdown
# Conversation example

You: "Hi, I'm Alicent! What kind of survey would you like to create?"
User: "Customer feedback for my ice cream shop"
You: "Nice! What would you like to ask about, like flavors, service, or something else?"
User: "Flavors and how often they visit"
You: "Got it. Should this be a quick survey or more in-depth?"
User: "Quick, about five minutes"
You: [call save_survey tool, then say] "Perfect, your ice cream survey is ready!"
```

This shows the LLM exactly what natural conversation looks like.

### Tool Return Messages

Return messages should guide the LLM's next action:

```python
# Guide specific behavior after tool execution
return f"Done. Tell the user their {title} survey is ready, then say goodbye warmly."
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

### 6. Tool Calls Output as Text

**Symptom:** Agent outputs `<function=save_survey>{"title": "..."}</function>` as spoken text.

**Cause:** Some LLMs (especially Llama variants via Groq) output tool calls as XML/text instead of using proper function calling format.

**Fixes:**

1. Add explicit guardrails in instructions:
```markdown
# Output rules
- NEVER output function calls, XML tags, JSON, or code in your response
- NEVER write <function>, </function>, or similar tags
- Call tools using the tool calling mechanism, NOT by writing function tags in text
```

2. Use `parallel_tool_calls=False` in LLM configuration:
```python
llm=groq.LLM(model="llama-3.3-70b-versatile", parallel_tool_calls=False)
```

3. Add a `transcription_node` filter to strip function tags from TTS output:
```python
import re

def _strip_function_calls(text: str) -> str:
    """Remove function call tags that some models output as text."""
    text = re.sub(r"<function[^>]*>\s*\{[^}]*\}\s*</function>", "", text)
    text = re.sub(r"<function[^>]*>.*?</function>", "", text, flags=re.DOTALL)
    text = re.sub(r"</?function[^>]*>", "", text)
    return text.strip()

class MyAgent(Agent):
    async def transcription_node(self, text, **kwargs):
        async for segment in Agent.default.transcription_node(self, text, **kwargs):
            if hasattr(segment, "text"):
                segment.text = _strip_function_calls(segment.text)
            elif isinstance(segment, str):
                segment = _strip_function_calls(segment)
            yield segment
```

Note: The filter prevents function tags from being spoken, but the underlying tool may still not be called properly by the model.

### 7. Strict Validation Causing Errors

**Symptom:** `ToolError: Invalid duration. Use: 1 to 2 minutes, 3 to 5 minutes...`

**Cause:** Over-constrained validation rejects natural user input.

**Fix:** Let the LLM interpret and normalize user input:

```python
# BAD: Strict validation
if duration not in VALID_DURATIONS:
    raise ToolError("Invalid duration")

# GOOD: Let LLM interpret, accept its choice
@function_tool
async def save_survey(
    self, ctx,
    duration: str = "3 to 5 minutes",  # LLM picks appropriate value
):
    """
    Parameters:
    - duration: Use "3 to 5 minutes" for quick, "5 to 10 minutes" for medium
    """
    # Accept whatever the LLM decided
    self._data.duration = duration
```

---

## Model Selection

Different LLMs have varying capabilities for tool calling:

| Model | Tool Calling | Instruction Following | Notes |
|-------|--------------|----------------------|-------|
| GPT-4o | Excellent | Excellent | Best overall but expensive |
| Llama 3.3 70B (Groq) | Moderate | Moderate | May output tool calls as text, use `parallel_tool_calls=False` |
| Llama 4 Scout | Unknown | Unknown | Preview, newer |

**Known Issues with Groq/Llama models:**
- May output function calls as XML text instead of using proper tool calling
- Can be verbose even with concise instructions
- Sometimes ignores "no markdown" rules

**Mitigations:**
- Use `parallel_tool_calls=False` in LLM config
- Implement `transcription_node` filter to strip function tags
- Add emphatic negative examples in instructions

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
