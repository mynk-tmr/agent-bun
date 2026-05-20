# Agent Design

The agent worker has a particular shape that deserves its own
description, because once you see it the rest of the Python code is
unsurprising.

## Why characters, not roles

A voice agent has two parts that change for different reasons: *who it
is* (its persona, voice, conversational style) and *what it does* (the
slots it must collect, the tools it can call, the order things happen
in). Mixed together they produce monsters — files called
`SurveyCreationAgent` and `SurveyExecutionAgent`, whose names mix the
mechanism and the behaviour, and which grow a tangle of conditional
prompts as the product evolves.

This codebase splits them. Each agent has a *name*: Alicent, who creates
surveys; Lily, who conducts them. The name is not decoration; it is the
unit of organisation. Each character has its own folder, with the same
three files inside:

```
src/<character>/
  agent.py      The Agent subclass. Identity and lifecycle.
  tasks.py      The AgentTask. Goal-bearing prompts and tools.
  workflow.py   The orchestration that ties them together.
```

If you want to know what Alicent does, you look in `alicent/`. You do
not grep for "creation" across the codebase. The
[CLAUDE.md](../apps/ai-agent/CLAUDE.md) note in `ai-agent/` reinforces
this: *never use generic functional names*.

## The three layers, and why three

The agent/task/workflow split looks at first like ceremony. It is not —
each layer earns its existence because it changes independently of the
others.

**The Agent** ([alicent/agent.py](../apps/ai-agent/src/alicent/agent.py),
[lily/agent.py](../apps/ai-agent/src/lily/agent.py)) carries the
character's identity. Its instructions are the *persona prompt* — output
rules, conversational style, who the agent is — and nothing else. The
agent owns `on_enter`, which is what LiveKit calls when the agent first
joins the room. It owns no tools.

**The Task** ([alicent/tasks.py](../apps/ai-agent/src/alicent/tasks.py),
[lily/tasks.py](../apps/ai-agent/src/lily/tasks.py)) is the goal-bearing
unit. Its instructions describe *what to achieve in this conversation*
— the slots to fill, the order to fill them in, the worked example of a
good dialogue. Its tools are the side-effecting verbs the LLM is allowed
to call when the goal is met (`save_survey`, `complete_survey`). When
the task is done, it calls `self.complete(value)` and the awaiting
workflow gets the value back.

**The Workflow** ([alicent/workflow.py](../apps/ai-agent/src/alicent/workflow.py),
[lily/workflow.py](../apps/ai-agent/src/lily/workflow.py)) is the
imperative outer shell. It greets the user, runs the task, handles the
post-processing (question generation, summary generation), publishes the
final UI message, and catches exceptions. There is no LLM here, just
ordinary Python.

The reason this split is worth the indirection is that the three layers
change for genuinely different reasons. *Persona* tweaks (warmer tone,
different name) touch only `agent.py`. *Behaviour* tweaks (ask one more
question, accept a wider range of inputs) touch only `tasks.py`.
*Plumbing* tweaks (regenerate questions on failure, publish an extra UI
event) touch only `workflow.py`. When you confuse them — putting the
goal in `agent.py`, say — every change touches the same file and
diffs get noisy.

## The base class

[shared/base.py](../apps/ai-agent/src/shared/base.py) defines
`BaseSurveyAgent`, which extends LiveKit's `Agent` with two things both
characters need:

1. A `set_room(room)` slot so the workflow can publish to the data
   channel.
2. A `transcription_node` override that filters `<function>` tags out of
   the text headed for the TTS.

The second of these is a workaround. The chosen LLM —
`llama-3.3-70b-versatile` via Groq — sometimes emits tool calls as
inline XML instead of using the proper tool-calling channel. Without
the filter, the TTS would happily *speak* `<function=save_survey>{…}`.
The override strips those tags before they reach speech. The
[Voice Agent Best Practices](VOICE_AGENT_BEST_PRACTICES.md) note
explains the underlying issue in more depth.

## The registry, and what it buys you

[shared/registry.py](../apps/ai-agent/src/shared/registry.py) is a
ten-line dispatch table:

```python
AGENT_REGISTRY: dict[str, AgentFactory] = {
    "survey_creation": _create_alicent_agent,
    "survey_run":      _create_lily_agent,
}

def create_agent(metadata: SessionMetadata) -> BaseSurveyAgent:
    ...
```

`main.py` calls `create_agent(metadata)` once per dispatch. That single
call is the seam between *the LiveKit worker, which is generic* and
*the character, which is specific*. Adding a third character is purely
local:

1. Create `src/marigold/` with `agent.py`, `tasks.py`, `workflow.py`.
2. Add `"survey_ab_test": _create_marigold_agent` to the registry.
3. Done.

No change to `main.py`, no change to the API, no change to the
frontend's dispatch payload beyond passing the new `session_type`
string. This is small and unglamorous, and it is one of the more
load-bearing pieces of the design.

## Why the tasks are coarse-grained

The first instinct when modelling a survey-creation conversation is to
make each slot its own task: `CollectTitleTask`, `CollectDurationTask`,
`CollectToneTask`, and so on. The codebase used to do this; it does not
any more. The reason is laid out in
[Voice Agent Best Practices](VOICE_AGENT_BEST_PRACTICES.md), but the
short version is that *one task with a single rich tool produces better
conversations than many tasks with narrow tools*.

`AlicentTask` is one task. It carries the entire goal — title, topics,
anonymity, duration, tone, question crafting — in its instructions. Its
single tool, `save_survey`, takes everything as parameters and has
sensible defaults so the agent can fall through if the user does not
volunteer something. The agent can ask things in any order it likes,
double back when a user changes their mind, and decide for itself when
it has enough.

The cost is that the prompt is longer and the tool signature is wider.
The benefit is that the agent feels like a person, not a form. For
voice, this is the right trade.

## What is shared, and what is not

Things that are properly shared between characters live in
[shared/](../apps/ai-agent/src/shared):

- `BaseSurveyAgent`, the LiveKit `Agent` extension.
- `create_agent`, the registry.
- `llm_chat`, a small retrying wrapper around the session LLM for
  *imperative* calls (used by the generators below — not by the
  conversational agent itself).
- `generate_survey_questions` and `generate_survey_summary`, which use
  the LLM to do work that does not need to be spoken: turning topics
  into questions, turning a transcript into a structured summary. These
  are not tools the LLM-in-conversation calls; they are utilities the
  *workflow* calls.

Things that are character-specific stay in the character's folder. The
test for whether something belongs in `shared/` is whether a second
character actually needs it. Tools, prompts, and instructions almost
never do.

## A note on the question/summary generators

The two generators are worth pointing out because they look at first
like they should be tools. They are not. They are imperative LLM calls
made by the workflow *after* the conversation has produced enough
structured data:

- `AlicentTask.save_survey` calls
  `generate_survey_questions(session, title, duration, topics, tones,
  user_questions)` to turn a handful of confirmed questions into a full
  question chain with IDs and `next_question_id` links.
- `LilyWorkflow.run` calls `generate_survey_summary(session, history)`
  after the survey conversation completes to produce a structured
  summary for the UI.

The distinction matters: a *tool* is something the LLM-in-conversation
decides to invoke; a *generator* is something we invoke against the LLM
to do offline work. They live in different layers for that reason.
