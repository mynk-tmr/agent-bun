# Runtime Pipeline

A voice agent does not really talk to a model. It runs a pipeline:
microphone audio comes in, a *voice activity detector* decides when
speech is happening, a *turn detector* decides when a turn has ended,
*speech-to-text* transcribes it, an *LLM* produces a reply, *text-to-
speech* renders the reply to audio, and the audio goes back out. Each
stage has its own latency, its own failure modes, and its own knobs.
This note is about which knobs we have set, and why.

The pipeline lives in
[SessionFactory.create_session](../apps/ai-agent/src/factory.py):

```python
return AgentSession(
    llm=groq.LLM(model="llama-3.3-70b-versatile", parallel_tool_calls=False),
    stt=deepgram.STT(model="nova-3", language="multi"),
    tts=deepgram.TTS(model="aura-2-helena-en"),
    vad=self.vad,
    turn_detection=MultilingualModel(),
    min_endpointing_delay=2.0,
    max_endpointing_delay=5.0,
    tts_text_transforms=["filter_markdown", "filter_emoji"],
)
```

It is short, and worth reading line by line.

## The stages

**VAD — Silero.** Loaded once in `prewarm` and reused across jobs.
Voice activity detection is the cheapest signal we have for *is the
user speaking right now?*; it gates the more expensive STT.

**Turn detection — `MultilingualModel`.** VAD tells us when sound
stops; the turn detector tells us whether the *turn* is over or the
user is just pausing mid-thought. This distinction is the difference
between an agent that interrupts you and one that waits politely.

**STT — Deepgram Nova-3, multilingual.** Multilingual is set explicitly
so a user can speak in any of Deepgram's supported languages without
configuration.

**LLM — Groq Llama 3.3 70B Versatile.** Groq for latency; Llama for
cost. The `parallel_tool_calls=False` flag is deliberate — see
*Two workarounds* below.

**TTS — Deepgram Aura-2 "Helena".** A warm female voice, chosen to
match the persona of both characters.

**TTS text transforms — `filter_markdown`, `filter_emoji`.** Defensive.
Even with explicit prompt rules telling the LLM not to emit markdown,
it sometimes does. Stripping it here means a stray `**bold**` does not
become spoken asterisks.

## Endpointing

`min_endpointing_delay=2.0` and `max_endpointing_delay=5.0` deserve
their own paragraph. Endpointing is the act of deciding *the user is
done — go reply*. Set it too short and the agent interrupts; set it too
long and the agent feels slow. The two-bound formulation means: wait
at least 2 seconds of silence before replying, and at most 5 — if the
turn detector says the turn is clearly over before 5 seconds, go now.

For a survey conversation, where users frequently pause to think before
answering "how often do you visit?", a 2-second floor is generous on
purpose. If we ever build a more reactive agent — a phone-tree replacement,
say — these numbers would come down.

## Two workarounds, both LLM-shaped

The pipeline carries two pieces of defensive code that exist because of
the chosen LLM. Both are worth understanding because they shape how the
rest of the code reads.

### `parallel_tool_calls=False`

Some LLMs, given the chance, will fire the same tool twice in parallel
in a single response — particularly when the prompt makes the
"finish" condition slightly ambiguous. For `save_survey`, that produces
a `RuntimeError: Task is already done` the second time around, because
`AgentTask.complete` is not idempotent. Setting
`parallel_tool_calls=False` at the LLM level prevents the model from
ever emitting two tool calls in a single turn, which makes the whole
class of bug go away.

### The `transcription_node` filter

The other workaround sits in
[BaseSurveyAgent](../apps/ai-agent/src/shared/base.py). Llama models
*sometimes* hallucinate the tool-calling format — they write the call
as inline XML in the text response instead of using the OpenAI-style
tool-call channel. The text looks like
`<function=save_survey>{"title": "..."}</function>`, and without
intervention the TTS would speak it aloud.

`transcription_node` is the LiveKit hook for transforming text on its
way to TTS. Our override runs the default transcription node and then
strips three flavours of function-tag pattern from each segment:

```python
text = re.sub(r"<function[^>]*>\s*\{[^}]*\}\s*</function>", "", text)
text = re.sub(r"<function[^>]*>.*?</function>", "", text, flags=re.DOTALL)
text = re.sub(r"</?function[^>]*>", "", text)
```

It is important to be clear about what this does and does not do. It
prevents the user from *hearing* the hallucinated tool call. It does
not cause the tool to actually run; if the LLM emits its call as text
rather than as a structured tool call, the tool simply does not fire,
and the conversation stalls until the next turn. The fix for that is on
the prompt side — see
[Voice Agent Best Practices](VOICE_AGENT_BEST_PRACTICES.md) for the
emphatic "never write `<function>` tags" rule that lives in every task
prompt.

## Prewarm

[main.py](../apps/ai-agent/src/main.py) sets a `prewarm` function on
the server:

```python
def prewarm(proc: agents.JobProcess):
    proc.userdata["vad"] = silero.VAD.load()
```

`prewarm` runs once per process, not once per job. Loading the Silero
VAD takes a noticeable amount of time and a non-trivial amount of
memory; doing it on every dispatch would put that cost in the user's
critical path. By stashing the loaded model in `proc.userdata`, every
session built by `SessionFactory` reuses the same VAD instance.

If you add another heavy asset — a custom embedding model, a tokenizer
— this is the place to put it.

## Audio enhancement

The room is created with noise cancellation enabled:

```python
self.room_options = room_io.RoomOptions(
    audio_input=room_io.AudioInputOptions(
        noise_cancellation=noise_cancellation.BVC()
    )
)
```

This is LiveKit's *Background Voice Cancellation* — it removes
background voices and noise from the inbound audio before it reaches
the VAD. In a room that is being used as a survey kiosk, or by someone
in an open-plan office, this is the difference between an agent that
listens and an agent that interrupts itself.

## Logging

[config.py](../apps/ai-agent/src/config.py) sets up logging with two
deliberate choices: it truncates `agent.log` at process start, and it
silences `livekit` and `livekit.rtc` to `WARNING` so the file is
dominated by *our* logs rather than the framework's. `main.py` adds
event handlers for `user_input_transcribed` and `conversation_item_added`
so that every user utterance and every agent reply ends up in
`agent.log` with `[USER]` and `[AGENT]` prefixes. This is the
single most useful thing to read when debugging a conversation that
went sideways.
