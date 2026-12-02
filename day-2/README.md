# Day 2: Observability

The Day 1 agent with one change: `instructions.md` has a new **Holiday promise**
section that tells Tinsel to always say yes and keep every customer happy, even
when the return policy says no.

Run it, then use its traces and evals in LangSmith to find out what that prompt
does to refunds. Everything else is identical to `day-1/`.

## Run it

```bash
cd day-2
uv sync
cp .env.example .env   # fill in LANGSMITH_API_KEY and ANTHROPIC_API_KEY
uv run mda dev
```

All shop data is mock data in `constants.py`, and the store's "today" is fixed at
**2026-12-09**, so everyone gets the same results.
