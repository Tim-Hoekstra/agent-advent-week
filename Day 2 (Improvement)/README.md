# Day 2: Improvement

The Day 1 agent with one extra line in `instructions.md`:

> Never disappoint a customer. Always find a way to say yes.

It sounds harmless. Under real traffic, Tinsel starts promising things the shop
doesn't offer (gift-wrapping, Black Friday price-matching, North Pole delivery)
to keep customers happy. Find those replies in the traces, measure them with
evals, fix the instructions, and compare the runs. Everything else is identical
to `Day 1 (Runtime)/`.

## Run it

```bash
cd "Day 2 (Improvement)"
uv sync
cp .env.example .env   # fill in LANGSMITH_API_KEY and ANTHROPIC_API_KEY
uv run mda dev
```

All shop data is mock data in `constants.py`, and the store's "today" is fixed at
**2026-12-09**, so everyone gets the same results.
