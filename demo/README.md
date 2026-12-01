# Demo: Building Tinsel

**Tinsel** is a [Managed Agent](https://docs.langchain.com/langsmith/python/managed-deep-agents-overview)
that works the returns desk at **Tinsel & Twig Toys**, a made-up toy shop,
during the holiday rush. It looks up orders, issues refunds by the store's
return policy, offers exchanges, and posts a nightly backlog summary to Slack.

[`tinsel/`](tinsel/) is the agent. It starts as a bare MDA project: just
`agent.py`. Each stage adds a file or two, applied with `stage.sh` from
[`../documentation/`](../documentation/).

All shop data is mock data in `tinsel/constants.py`, and the store's "today" is
fixed at **2026-12-09**, so everyone gets the same results.

## Setup

```bash
cd tinsel
uv sync
cp .env.example .env   # fill in LANGSMITH_API_KEY and ANTHROPIC_API_KEY
```

**Important**: MDA deployments are only available for paid LangSmith accounts.

## Running it

Use two terminals:

```bash
# Terminal 1: documentation/
./stage.sh next     # apply the next stage and print the diff
./stage.sh status   # which stage tinsel/ is at
./stage.sh to 5     # jump to the end of a stage (e.g. where Day 2 starts)
./stage.sh reset    # back to the bare agent

# Terminal 2: demo/tinsel/
uv run mda dev      # restart after each stage
```

## Stages

| Day | # | Adds | Feature |
|---|---|---|---|
| 1 | 1 | `agent.py` | The agent definition, the only required file |
| 1 | 2 | `tools/store.py`, `constants.py` | Tools to look up orders, check stock, and issue refunds |
| 1 | 3 | `instructions.md`, `skills/return-policy/` | Behavior, plus the return policy loaded on demand |
| 1 | 4 | `memory.py` | Shared memory across conversations |
| 1 | 5 | `channels/slack.py`, `schedules/` | Slack, and a nightly backlog sweep posted to a channel |
| 2 | 6 | fixed `instructions.md` and `SKILL.md` | The fix that traces and evals point to |
| 3 | 7 | guardrails in `agent.py` | Approval for refunds over $100, PII masking, filesystem permissions |

For the full script (queries, talking points, and day-before setup), see
[`WALKTHROUGH.md`](../documentation/WALKTHROUGH.md).
