# Architecture

A voice-driven survey product has a peculiar shape. The interesting
behaviour — *how the agent talks, what it asks, when it stops* — wants
to live in Python, because that is where the LiveKit Agents SDK has its
weight. The user-facing surface, on the other hand, is a static web page
that the user opens in a browser. Between them sits a media plane
(LiveKit) that carries the audio and a control plane (our API) that
hands out tokens and tells the agent to come into the room.

The repository is laid out to keep those four concerns separate:

```
apps/
  frontend/        Astro static site — joins the LiveKit room, renders the UI
  api/             Hono on Bun — mints tokens, dispatches the agent
  livekit-server/  LiveKit SFU — local instance for development
  ai-agent/        Python (uv) — the agent worker that joins each room
packages/
  shared/          TypeScript types that cross the API ↔ frontend boundary
```

Each `apps/*` directory is an independently runnable process. `turbo dev`
brings them up together; in production they would be deployed
independently. The only thing that ties them together at runtime is the
LiveKit room.

## The four processes

It is worth being explicit about what each process is *for*, because the
separation is load-bearing.

**The frontend** is an Astro site under [apps/frontend](../apps/frontend).
It is static — `output: "static"` in
[astro.config.mjs](../apps/frontend/astro.config.mjs) — and intentionally
thin. It calls the API to get connection details, joins a LiveKit room
as a participant, streams the microphone in, plays the agent's voice
back, and listens to a data channel for UI updates. It owns no business
logic.

**The API** is a Hono service in [apps/api](../apps/api) running on Bun.
Its job is small and bounded: validate a request, ask LiveKit for a
participant token, and tell LiveKit to dispatch an agent into the room.
The interesting endpoint is
[`/api/livekit/dispatchAgent`](../apps/api/src/routes/livekit.ts), which
packages a `session_type` and (optionally) a `template` into the
dispatch metadata. That metadata is the *only* piece of state that
crosses the wire to the agent process.

**The LiveKit server** is the SFU. In development it is the prebuilt
binary in [apps/livekit-server](../apps/livekit-server), configured by
[config.yaml](../apps/livekit-server/config.yaml). It is the medium —
not a part of our system except by interface.

**The agent worker** is a Python process under
[apps/ai-agent](../apps/ai-agent). It registers with LiveKit as
`agent_name="survey-agent"` (see
[main.py](../apps/ai-agent/src/main.py)) and waits to be dispatched. On
dispatch, it reads the metadata, builds the appropriate agent (Alicent
or Lily), and runs a conversational task to completion. The interesting
behaviour of the product lives here.

## A session, end-to-end

A useful way to read the system is to follow a single session through
it.

1. The user opens the frontend. The page calls the API for connection
   details.
2. The API generates a LiveKit participant token and returns it. (The
   stub in [livekit.ts](../apps/api/src/routes/livekit.ts) currently
   echoes the body; in a real deployment this is where token signing
   happens.)
3. The frontend joins the LiveKit room with that token.
4. The frontend calls `/api/livekit/dispatchAgent` with a `session_type`
   — either `survey_creation` (start a new survey with Alicent) or
   `survey_run` (run an existing template with Lily, in which case the
   template is sent along too).
5. The API uses `AgentDispatchClient` to ask LiveKit to bring an agent
   into the room. The `session_type` and `template` ride along as
   stringified JSON metadata.
6. The agent worker receives the dispatch. Its `entrypoint` parses the
   metadata, asks `create_agent` to build the right `Agent` subclass,
   and starts an `AgentSession`. The agent joins the room.
7. The two participants now talk. The agent runs an `AgentTask`, calls
   its tool when it has enough information, and along the way publishes
   structured updates to the `ui_render` data-channel topic. The
   frontend re-renders as those arrive.
8. When the task completes, the agent sends a *completion* message on
   the data channel, generates a summary (in the Lily case), and the
   session winds down.

There are only two pieces of state that flow between processes: the
**dispatch metadata** going into the room, and the **UI render
messages** coming out. Everything else is local to one process.

## The dispatch metadata as a router

It is tempting to think of the API as choosing which agent runs. It does
not. The API is type-agnostic; it just forwards the `session_type` it
was given. The actual routing happens inside the agent worker, in
[shared/registry.py](../apps/ai-agent/src/shared/registry.py):

```python
AGENT_REGISTRY: dict[str, AgentFactory] = {
    "survey_creation": _create_alicent_agent,
    "survey_run": _create_lily_agent,
}
```

This is a small thing, but it has a useful consequence. Adding a new
agent character — say, a *Marigold* who runs A/B tests on a finished
survey — requires no change to the API or the frontend's dispatch call.
You write the agent, register the factory, and pick a `session_type`
string. The control plane carries arbitrary metadata; it does not need
to understand it. See [Agent Design](AGENT_DESIGN.md) for what such an
addition looks like in practice.

## What the shared package is, and what it is not

[packages/shared](../packages/shared) holds the TypeScript types that
the *frontend* needs to consume what the *API* and *agent* emit:
`SurveyTemplate`, `CompleteSurveyData`, `SurveySummaries`, and so on. It
is, in effect, an inert mirror of the Python dataclasses in
[ai-agent/src/models](../apps/ai-agent/src/models).

The mirror is by hand. There is no codegen, and the two definitions can
drift. That is acceptable while the schema is small and one team owns
both sides; if either ceases to be true, this is the obvious seam to
introduce a schema-first contract (JSON Schema, protobuf, or similar).

## Where the work happens

If you are wondering where to look first when something is wrong:

- *Audio is broken or laggy.* The pipeline lives in
  [factory.py](../apps/ai-agent/src/factory.py) — VAD, STT, LLM, TTS,
  turn detection, endpointing delays. See
  [Runtime Pipeline](RUNTIME_PIPELINE.md).
- *The agent says the wrong thing or calls a tool wrongly.* The prompts
  are in `tasks.py` under each character folder
  ([alicent](../apps/ai-agent/src/alicent/tasks.py),
  [lily](../apps/ai-agent/src/lily/tasks.py)). See
  [Voice Agent Best Practices](VOICE_AGENT_BEST_PRACTICES.md).
- *The UI does not update.* The publisher is
  [ui_publisher.py](../apps/ai-agent/src/communication/ui_publisher.py).
  See [UI Protocol](UI_PROTOCOL.md).
- *The wrong agent showed up.* Check the dispatch metadata at
  [livekit.ts](../apps/api/src/routes/livekit.ts) and the routing in
  [registry.py](../apps/ai-agent/src/shared/registry.py).
