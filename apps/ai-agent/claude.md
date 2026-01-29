# Claude Code Guidelines for AI Agent

## Documentation

ALWAYS Read [docs/VOICE_AGENT_BEST_PRACTICES.md](../docs/VOICE_AGENT_BEST_PRACTICES.md) for:
- When you are about to tweak Prompts or Tools
- Prompt structure (Identity, Output rules, Goal, Tools, Conversation example)
- Tool calling best practices
- Task design patterns
- Common pitfalls and fixes

## Naming Conventions

Use character names consistently across all layers:

| Character | Role | Files |
|-----------|------|-------|
| Alicent | Survey creation | `agents/alicent.py`, `tasks/alicent.py`, `workflows/alicent.py` |
| Lily | Survey conducting | `agents/lily.py`, `tasks/lily.py`, `workflows/lily.py` |

**Never use generic functional names** like `FrontdeskAgent`, `SurveyExecutionAgent`.

## Before Committing

```bash
bun lint:fix
bun typecheck
```

## Common Mistakes

1. Using functional names instead of character names
2. Forgetting "You are interacting via voice" in prompts
3. Over-engineering with too many small tasks (prefer single conversational task)
4. Strict validation that rejects natural language (let LLM interpret)
5. Missing "DO NOT call if..." in tool descriptions
6. Not confirming important data before saving
7. Not updating docs/ with new learnings
