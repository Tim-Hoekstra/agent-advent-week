# Agentic Advent Week

A three-day webinar on Managed Deep Agents, built around one agent: **Tinsel**,
the returns-desk elf at Tinsel & Twig Toys.

Each day has its own complete agent, so you can download one folder and run it.

| Day | Folder | Theme | What's different |
|---|---|---|---|
| 1 | [`day-1/`](day-1/) | Runtime | The standard Managed Deep Agent: tools, instructions, a return-policy skill, memory, Slack, and a nightly schedule |
| 2 | [`day-2/`](day-2/) | Observability | Day 1 plus a system prompt that makes Tinsel always say yes to the customer. Traces and evals show what that does to refunds |
| 3 | [`day-3/`](day-3/) | Governance | Day 1 plus guardrails: approval for big refunds, PII masking, and filesystem permissions |

- [`demo/`](demo/) is the presenter's build of the agent, assembled stage by stage with `documentation/stage.sh`.
- [`documentation/`](documentation/) contains the presenter's script, the stages, and the helper scripts.
