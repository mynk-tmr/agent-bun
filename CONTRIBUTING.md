# Contributing

This note is for people writing code in `agent-bun`. It assumes you have
already read [the README](README.md) and skimmed
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md); both are short, and the
guidance below leans on them.

The intent here is not to enumerate every rule the tooling already
enforces. It is to capture the handful of *judgement* calls that the
linters cannot make for you, and to point you at the right place when
you are adding something new.

## Before you start

Make sure your local checkout is healthy:

```bash
bun sync
bun lint
bun typecheck
bun test
```

If any of those fail on a clean tree, fix that before you write any new
code. The build going red later then unambiguously means you broke
something.

## The conventions that matter

### Characters, not roles

Every agent in this codebase has a human name: **Alicent** creates
surveys, **Lily** conducts them. The name is the unit of organisation,
not decoration.

Do not write `SurveyCreationAgent`, `SurveyExecutionAgent`,
`FrontdeskAgent`. The reasoning is in
[docs/AGENT_DESIGN.md](docs/AGENT_DESIGN.md); the short version is that
character names keep persona separate from behaviour, and behaviour
separate from plumbing. Functional names mix all three and produce
files that change for too many reasons.

When you add an agent, pick a name first and put everything under
`apps/ai-agent/src/<name>/`.

### The agent / task / workflow split

Inside a character folder there are exactly three files, and they each
mean something specific:

| File          | Owns                                                |
|---------------|-----------------------------------------------------|
| `agent.py`    | Persona, output rules, `on_enter`. No tools.        |
| `tasks.py`    | Goal-bearing instructions and the tools the LLM may call. |
| `workflow.py` | Imperative outer shell — orchestration, error handling, publishing. |

If you find yourself putting the goal in `agent.py`, or LLM-driving
code in `workflow.py`, stop. The split is load-bearing because the
three change for genuinely different reasons. See
[docs/AGENT_DESIGN.md](docs/AGENT_DESIGN.md) for the longer argument.

### One coarse task beats many fine ones

When in doubt about how to structure a conversation, write *one* task
with a rich tool and sensible defaults rather than many tasks with
narrow tools. The history of this is in
[docs/VOICE_AGENT_BEST_PRACTICES.md](docs/VOICE_AGENT_BEST_PRACTICES.md);
the version of this codebase before
[aba4a13](https://github.com/) used the many-tasks pattern and the
conversations felt like form-filling. They do not now, and that is why.

### Voice prompts have rules

Before you change a prompt, read
[docs/VOICE_AGENT_BEST_PRACTICES.md](docs/VOICE_AGENT_BEST_PRACTICES.md).
Every prompt needs an explicit *output rules* section ("you are
interacting via voice"), every tool needs a *DO NOT call if…* clause,
and no tool description should be one line. Skipping any of these
produces an agent that speaks markdown, calls tools at the wrong time,
or both.

## Recipes

These cover the most common kinds of change. Each one points to the
file you will end up editing.

### Adding a new agent character

1. Pick a name. `src/marigold/` or whatever.
2. Create the three files. The easiest path is to copy
   [`alicent/`](apps/ai-agent/src/alicent) and rewrite from there.
   `BaseSurveyAgent` will give you the room handle and the function-tag
   transcription filter for free.
3. Register a factory in
   [`shared/registry.py`](apps/ai-agent/src/shared/registry.py) under a
   new `session_type` string. *No other file needs to change* — not
   `main.py`, not the API, not the frontend's dispatch payload.
4. From the frontend, pass the new `session_type` when calling
   `/api/livekit/dispatchAgent`.

### Adding a new tool to an existing agent

Tools live on the task, not the agent. Add a `@function_tool` method
to the relevant `tasks.py`. The docstring is the prompt — be explicit
about *when* it should and *should not* be called, what the parameters
mean, and what the return string should say to the model.

### Adding a new UI event

Read [docs/UI_PROTOCOL.md](docs/UI_PROTOCOL.md) first. Most new state
belongs in `survey_creation_progress` — add a field to the relevant
dataclass in [`models/`](apps/ai-agent/src/models) and the mirror in
[`packages/shared/src/index.ts`](packages/shared/src/index.ts) in the
same change. Add a new `message_type` only when the UI must transition
in a way that re-rendering cannot express (an animation, a navigation,
a sound).

### Adding a new pipeline stage or model

The pipeline lives in
[`factory.py`](apps/ai-agent/src/factory.py). Read
[docs/RUNTIME_PIPELINE.md](docs/RUNTIME_PIPELINE.md) before changing
anything there — the two workarounds (`parallel_tool_calls=False` and
the `transcription_node` filter) are model-specific, and you may need
to revisit them if you change the LLM.

If you load a new heavy asset (an embedder, a tokenizer), put it in
`prewarm` so it loads once per process instead of once per session.

## Before you commit

Run, in order:

```bash
bun lint:fix
bun typecheck
bun test
```

`bun lint:fix` runs Biome on the TypeScript and Ruff on the Python.
`bun typecheck` runs `tsc`, `astro check`, and `pyrefly`. Both must
pass on a clean tree.

### Commits

Follow Conventional Commits — the existing log shows the style:

```
feat: improve tool call consistency
fix: add consistent logs for llm outputs in agent.log
refactor: reorganize to character-based folder structure
chore(repo): bump dependencies and tsconfigs
```

Keep the subject under 70 characters. Use the body for the *why*, not
the *what*. The diff is the what.

## Documentation

When the change is interesting enough that someone reading the diff in
six months would want to know *why*, update the relevant doc in the
same PR:

- *Cross-process behaviour or session lifecycle* →
  [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- *Agent structure, character pattern, or shared utilities* →
  [docs/AGENT_DESIGN.md](docs/AGENT_DESIGN.md)
- *Pipeline, models, or model-specific workarounds* →
  [docs/RUNTIME_PIPELINE.md](docs/RUNTIME_PIPELINE.md)
- *Data-channel messages* →
  [docs/UI_PROTOCOL.md](docs/UI_PROTOCOL.md)
- *Prompt or tool-calling heuristics* →
  [docs/VOICE_AGENT_BEST_PRACTICES.md](docs/VOICE_AGENT_BEST_PRACTICES.md)

A new doc is rarely the right answer. Prefer growing an existing one
until it is genuinely too long to follow.

## The common mistakes

These have all been made in this codebase at least once. They are
worth naming so they are not made again.

1. *Using a functional name instead of a character name* for an agent.
2. *Forgetting the "you are interacting via voice" preamble* in a new
   prompt — the agent will speak markdown and bullet points.
3. *Splitting a conversation into many small tasks*. Prefer one task
   with a rich tool.
4. *Strict validation in a tool* (`if duration not in VALID:
   raise ToolError`) that rejects natural-language input the LLM
   reasonably produced. Accept it; let the LLM be the validator.
5. *Omitting "DO NOT call if…"* from a tool description. The LLM will
   call it at the wrong time.
6. *Adding a new `message_type`* when extending an existing payload
   would do.
7. *Forgetting the TypeScript mirror* when changing a Python
   dataclass. The frontend will silently miss the field.
