# Agentic Advent Week

A three-day webinar on Managed Deep Agents, built around one agent: **Tinsel**,
the returns-desk elf at Tinsel & Twig Toys.

Each day has its own complete agent, so you can download one folder and run it.

| Day | Folder | Theme | What's different |
|---|---|---|---|
| 1 | [Day 1 (Runtime)](Day%201%20%28Runtime%29/) | Runtime | The standard Managed Deep Agent: tools, instructions, a return-policy skill, memory, Slack, and a nightly schedule |
| 2 | [Day 2 (Improvement)](Day%202%20%28Improvement%29/) | Improvement | Day 1 plus one line in the system prompt: "always find a way to say yes." Traces and evals catch Tinsel inventing services to please customers, then a fix is measured |
| 3 | [Day 3 (Governance)](Day%203%20%28Governance%29/) | Governance | Day 2 with its fix, plus guardrails: approval for big refunds, PII masking, and filesystem permissions |

- [`demo/`](demo/) is the presenter's build of the agent, assembled stage by stage with `documentation/stage.sh`.
- [`documentation/`](documentation/) contains the presenter's script, the stages, and the helper scripts.
