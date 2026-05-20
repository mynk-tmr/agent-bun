# Documentation

This folder collects the architectural notes for `agent-bun` — a monorepo
that builds and runs voice-driven surveys on top of LiveKit. The papers
here are deliberately short. They describe the *shape* of the system, not
every endpoint and field; the code is the source of truth for those.

Read them in this order if you are new:

1. [Architecture](ARCHITECTURE.md) — the system as a whole, the four
   processes that make it up, and what flows between them.
2. [Agent Design](AGENT_DESIGN.md) — the character-based pattern that
   organises the Python side (Alicent, Lily, and what they share).
3. [Runtime Pipeline](RUNTIME_PIPELINE.md) — the STT–LLM–TTS chain, the
   parts LiveKit provides, and the parts we override.
4. [UI Protocol](UI_PROTOCOL.md) — the data-channel contract by which the
   agent drives the frontend.

For the *content* of the prompts and the heuristics that govern tool
calls, see [Voice Agent Best Practices](VOICE_AGENT_BEST_PRACTICES.md).
That note pre-dates these, and is where new prompt-engineering learnings
should continue to land.
