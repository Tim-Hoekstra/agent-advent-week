# Day 1: Runtime

**Tinsel**, the returns-desk elf at Tinsel & Twig Toys, as a standard Managed
Deep Agent. It looks up orders, issues refunds by the store's return policy,
offers exchanges, remembers store-wide lessons, and posts a nightly backlog
summary to Slack.

| File | What it does |
|---|---|
| `agent.py` | The agent definition and its tools |
| `tools/store.py`, `constants.py` | Tools and mock shop data |
| `instructions.md` | Tinsel's voice and how to help |
| `skills/return-policy/` | The return policy, loaded when needed |
| `memory.py` | Shared memory across conversations |
| `channels/slack.py`, `schedules/` | Slack, and a nightly backlog sweep |

## Run it

```bash
cd "Day 1 (Runtime)"
uv sync
cp .env.example .env   # fill in LANGSMITH_API_KEY and ANTHROPIC_API_KEY
uv run mda dev
```

All shop data is mock data in `constants.py`, and the store's "today" is fixed at
**2026-12-09**, so everyone gets the same results.
