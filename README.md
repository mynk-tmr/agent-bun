# Agent Bun

A full-stack monorepo with real-time communication and AI capabilities.

## Stack

- **Frontend**: Astro + Tailwind CSS
- **API**: Hono (Bun)
- **AI Agent**: Python + LiveKit Agents
- **LiveKit Server**: Real-time video/audio
- **Tooling**: Turbo, Biome, TypeScript

## Quickstart

### Prerequisites

- [Bun](https://bun.sh/) 1.3.6+
- [UV](https://docs.astral.sh/uv/) (Python package manager)
- Python 3.13+
- [livekit-server.exe](https://github.com/livekit/livekit/releases)

### Install

```bash
# Install if not already
mise use -g bun
mise use -g uv
mise use -g python@3.13  # livekit needs <3.14

# Install all dependencies (JS + Python)
bun sync
cd apps/ai-agent && bun dl-files
```

### Development

```bash
#Copy all .env copy -> .env

# Run all apps
bun dev
```

### Lint

```bash
bun lint:fix    # Run both biome and ruff linters
```

## Project Structure

```
apps/
  api/            # Hono API server
  frontend/       # Astro frontend
  ai-agent/       # Python AI agent
  livekit-server/ # LiveKit instance (place .exe here)
packages/
  shared/         # Shared TypeScript utilities
```
