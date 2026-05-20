# agent-bun

A monorepo that builds and runs voice-driven surveys on top of
[LiveKit](https://livekit.io). Two characters live inside it: **Alicent**,
who helps a user design a survey by talking to them, and **Lily**, who
later conducts that survey with respondents and summarises what she
hears.

The product is split across four processes — a static Astro frontend, a
Hono control-plane API, a LiveKit SFU, and a Python agent worker — that
meet inside a LiveKit room. The repository is organised so each
process is independently runnable and independently deployable.

## Documentation

Architectural notes live in [docs/](docs/). Start there if you want to
understand the system before changing it:

- [Architecture](docs/ARCHITECTURE.md) — the four processes and how a
  session flows through them.
- [Agent Design](docs/AGENT_DESIGN.md) — the character-based pattern,
  and the agent/task/workflow split inside the Python worker.
- [Runtime Pipeline](docs/RUNTIME_PIPELINE.md) — STT, LLM, TTS, VAD,
  endpointing, and the two workarounds the chosen LLM forces on us.
- [UI Protocol](docs/UI_PROTOCOL.md) — the data-channel contract that
  drives the frontend.
- [Voice Agent Best Practices](docs/VOICE_AGENT_BEST_PRACTICES.md) —
  prompt structure, tool-calling heuristics, and common pitfalls.

If you are about to *contribute* code, read
[CONTRIBUTING.md](CONTRIBUTING.md) first.

## Layout

```
apps/
  frontend/        Astro static site
  api/             Hono on Bun — token mint and agent dispatch
  ai-agent/        Python (uv) — Alicent and Lily live here
  livekit-server/  Local LiveKit binary for development
packages/
  shared/          TypeScript types shared by frontend and API
```

## Quickstart

### Prerequisites

You need three runtimes: Bun for the JavaScript side, uv with Python
3.13 for the agent, and the LiveKit server binary for the local SFU.
The easiest way to pin them is [mise](https://mise.jdx.dev):

```bash
mise use -g bun
mise use -g uv
mise use -g python@3.13   # livekit-agents currently needs <3.14
```

Then download the [LiveKit server](https://github.com/livekit/livekit/releases)
binary and place it at `apps/livekit-server/livekit-server.exe`.

### Install

```bash
bun sync                              # JS deps + Python deps in one shot
cd apps/ai-agent && bun dl-files      # downloads the turn-detector model
```

### Configure

Each app has an `.env copy` file; copy each to `.env` and fill in the
secrets (Deepgram, Groq, LiveKit). The local LiveKit keys are baked
into [apps/livekit-server/config.yaml](apps/livekit-server/config.yaml)
for development.

### Run

```bash
bun dev      # turbo brings up all four processes together
```

The frontend will be served on port 4000.

### Common tasks

```bash
bun lint:fix       # Biome (JS/TS) + Ruff (Python)
bun typecheck      # tsc + astro check + pyrefly
bun test           # vitest + pytest
bun build          # production builds
```

## Stack

- **Frontend** — Astro 6, Tailwind 4
- **API** — Hono on Bun
- **Agent** — Python 3.13, [livekit-agents](https://docs.livekit.io/agents/),
  Groq Llama 3.3 70B, Deepgram STT + TTS, Silero VAD
- **Media** — LiveKit
- **Tooling** — Turborepo, Biome, Ruff, pyrefly, TypeScript
