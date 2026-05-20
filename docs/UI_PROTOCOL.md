# UI Protocol

A voice agent that runs entirely in the user's ear is hard to use. The
user wants to *see* the survey taking shape as they describe it, and to
*see* the summary when they are done. That visible state is owned by
the frontend, but the events that drive it originate in the Python
agent. They flow across a LiveKit data channel.

This note describes the channel: the topic, the envelope, the message
types, and the rules.

## The channel

LiveKit gives every room a reliable, in-order data channel separate
from the audio tracks. The agent publishes; the frontend subscribes.
The topic is a single constant:

```python
UI_RENDER_TOPIC = "ui_render"
```

defined in
[ui_publisher.py](../apps/ai-agent/src/communication/ui_publisher.py).
Everything UI-bound goes through this topic. There are no other
agent-to-frontend channels.

## The envelope

Every message is a JSON object with two top-level keys:

```json
{
  "message_type": "<string>",
  "data":         { ... }
}
```

`message_type` is the discriminator the frontend switches on. `data` is
the payload, whose shape depends on the type.

This is a small choice but worth being explicit about. The alternative
— a flat object with a `kind` field on the payload itself — leaks
schema concerns into every consumer. The envelope keeps routing and
content cleanly separated.

## The three message types

There are exactly three message types today. They are emitted in two
distinct flows.

### `survey_creation_progress`

Sent by Alicent as the survey takes shape. Payload is the current
`CompleteSurveyData` dataclass, serialised with `dataclasses.asdict`:

```json
{
  "message_type": "survey_creation_progress",
  "data": {
    "survey_title": "Customer feedback for my bakery",
    "estimated_duration": "3 to 5 minutes",
    "topics": ["product quality", "service"],
    "is_anonymous": true,
    "allows_multiple_attempts": false,
    "survey_tones": ["casual"],
    "survey_style": "pulse",
    "questions": [ { "question_id": "...", "question_text": "...",
                     "question_purpose": "...", "next_question_id": "..." } ],
    "first_question_id": "...",
    "survey_template_id": "...",
    "created_timestamp": 1716304567000,
    "is_complete": false
  }
}
```

The frontend receives this twice during a session: once when
`save_survey` is first called (with `is_complete=False`, no
`questions`), and again after the questions have been generated (with
`is_complete=True` and the full question chain). The UI uses these
events to animate the survey appearing in the right-hand pane as the
user describes it.

### `survey_creation_completion`

Sent by Alicent immediately after the second `_progress` message, as a
distinct end-of-flow signal:

```json
{
  "message_type": "survey_creation_completion",
  "data": {
    "message":   "Survey creation completed.",
    "timestamp": 1716304567123
  }
}
```

Carrying both *progress with `is_complete=True`* and a *completion
event* is intentional duplication: the progress stream is for state,
the completion event is for transitions. A frontend that wants to play
a chime or animate a checkmark listens for the latter; a frontend that
just renders the current survey watches the former. Either works in
isolation.

### `survey_execution_completion`

Sent by Lily once the survey conversation has ended and the summary
has been generated:

```json
{
  "message_type": "survey_execution_completion",
  "data": {
    "survey_summary": {
      "results": [
        { "head": "Product quality", "details": ["...", "..."] },
        { "head": "Service",         "details": ["...", "..."] }
      ]
    },
    "message":   "Survey execution completed.",
    "timestamp": 1716304890456
  }
}
```

There is no per-question progress event for Lily, because Lily reads
questions from the template the frontend already has. The frontend can
follow along by listening to the audio and the transcription; the only
new state at completion is the *summary*, which arrives in this one
message.

## Failure semantics

The publisher
([`_send_update`](../apps/ai-agent/src/communication/ui_publisher.py))
returns a `bool` and never raises. If the local participant is gone —
because the user closed their tab, or the network dropped — the
publish is silently logged and the workflow continues. This is the
right behaviour for a notification stream: it is more important that
the agent finishes processing than that the UI sees the result, and
the UI can always re-fetch on reconnect.

The room reference is held weakly through `BaseSurveyAgent._room`. The
workflow checks for `None` before publishing; an agent dispatched
outside a room context (e.g. in a unit test) simply does not emit UI
events.

## When to add a new message type

The temptation, when adding any new UI feature, is to add a new
`message_type`. Resist it. Most new UI state belongs in
`survey_creation_progress` — that message exists precisely so that the
UI mirrors the agent's evolving state, and adding a field to the
dataclass is cheaper than coordinating a new event across both ends.

New message types earn their existence only when they represent a
*transition* the UI must react to in some way other than re-rendering:
a celebration animation, a navigation, a sound. The two `_completion`
events meet that bar. A hypothetical `agent_error` event would too.
"User typed something" would not.

## The TypeScript mirror

The frontend types in [packages/shared](../packages/shared/src/index.ts)
mirror the Python dataclasses. They are not generated; if you add a
field to `CompleteSurveyData` in
[models/survey.py](../apps/ai-agent/src/models/survey.py), add it to
`shared/src/index.ts` in the same change. The discipline of editing
both files together is a small price for not depending on a codegen
toolchain. If the schemas grow large enough that drift becomes a real
risk, that is the moment to introduce one.
