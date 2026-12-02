# Day 3: Governance

The Day 2 agent with its fix in place (`instructions.md` now says to offer only
what the return policy lists), plus guardrails in `agent.py`:

| Guardrail | How |
|---|---|
| Human approval | Refunds over $100 pause for approve, edit, or reject |
| PII | Card numbers masked, emails redacted, on input, output, and tool results |
| Read-only policies | Writes to `/policies/**` are denied |
| Reviewed memory | Writes to `/memories/**` pause for review |

## Run it

```bash
cd day-3
uv sync
cp .env.example .env   # fill in LANGSMITH_API_KEY and ANTHROPIC_API_KEY
uv run mda dev
```

All shop data is mock data in `constants.py`, and the store's "today" is fixed at
**2026-12-09**, so everyone gets the same results.
