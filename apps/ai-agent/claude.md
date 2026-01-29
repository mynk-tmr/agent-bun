# Claude Code Guidelines for AI Agent

## Documentation

ALWAYS Read [docs/VOICE_AGENT_BEST_PRACTICES.md](../docs/VOICE_AGENT_BEST_PRACTICES.md) for:
- When you are about to tweak Prompts or Tools
- Prompt structure (Identity, Output rules, Goal, Tools, Conversation example)
- Tool calling best practices
- Task design patterns
- Common pitfalls and fixes

## Project Structure

Each character has their own folder with agent, tasks, and workflow:

```
src/
  alicent/           # Survey creation agent
    agent.py         # AlicentAgent class
    tasks.py         # AlicentTask with save_survey tool
    workflow.py      # AlicentWorkflow orchestration
  lily/              # Survey conducting agent
    agent.py         # LilyAgent class
    tasks.py         # LilyTask with complete_survey tool
    workflow.py      # LilyWorkflow orchestration
  shared/            # Shared components
    base.py          # BaseSurveyAgent base class
    generators.py    # LLM-based question/summary generators
    registry.py      # Agent factory (create_agent)
    utils.py         # Utility functions (llm_chat, extract_json_*)
```

## Naming Conventions

Use character names consistently. **Never use generic functional names** like `FrontdeskAgent`, `SurveyExecutionAgent`.

| Character | Role |
|-----------|------|
| Alicent | Survey creation |
| Lily | Survey conducting |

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
