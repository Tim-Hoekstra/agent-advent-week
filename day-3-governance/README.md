# Day 3: Governance

> [!NOTE]
> Haven't set up your LangSmith workspace yet? Follow the
> **[setup guide](https://docs.google.com/document/d/1sO51cCsKR3BA5KC0KPBOOMOcDYJndi6qAT56gydK8OQ/edit?usp=sharing)** first. See the [main README](../README.md) for details.

The Day 2 agent with its fixes in place (`instructions.md` now says to stay kind
with frustrated customers and to issue a refund only when the customer asks for
their money back), plus guardrails:

| Guardrail | Where | How |
|---|---|---|
| Human approval | `agent.py` | Refunds over $100 pause for approve, edit, or reject |
| PII | `middleware/pii.py` | Card numbers masked, emails redacted, on input, output, and tool results |
| Loop limits | `middleware/limits.py` | At most 25 model calls and 10 order lookups per run |
| Read-only policies | `agent.py` | Writes to `/skills/**` (the return policy) are denied |
| Locked coupons | `agent.py` | Writes to `/coupons/**` (discount codes) are denied |
| Reviewed memory | `agent.py` | Writes to shared memory (`/memories/agent/**`) pause for review |
| Per-user memory | `memory.py` | Each caller gets a private `/memories/user/`; personal details stay out of shared memory |

## Run it

```bash
cd day-3-governance
uv sync
cp .env.example .env   # fill in LANGSMITH_API_KEY and ANTHROPIC_API_KEY (or use the LLM Gateway)
uv run mda dev
```

All shop data is mock data in `constants.py`, and the store's "today" is fixed at
**2026-12-09**, so everyone gets the same results.
