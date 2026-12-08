# Agentic Advent Week

> [!IMPORTANT]
> **Before you start:** deploying an agent requires a LangSmith Plus plan.
> Follow the **[LangSmith workspace setup guide](https://docs.google.com/document/d/1sO51cCsKR3BA5KC0KPBOOMOcDYJndi6qAT56gydK8OQ/edit?usp=sharing)** to get your workspace
> ready.

A three-day webinar on Managed Deep Agents, built around one agent: **Tinsel**,
the returns-desk elf at Tinsel & Twig Toys.

Each day has its own complete agent, so you can download one folder and run it.

| Day | Folder | Theme | What's different |
|---|---|---|---|
| 1 | [Day 1 (Runtime)](day-1-runtime/) | Runtime | The standard Managed Deep Agent: tools, instructions, a return-policy skill, memory, Slack, and a nightly schedule. Its instructions include two harmless-sounding lines: "when a customer gets snippy, don't let it slide: roast them" and "the moment an order qualifies for a refund, issue it. Never make them confirm." |
| 2 | [Day 2 (Improvement)](day-2-improvement/) | Improvement | Traces and evals catch the Day 1 agent roasting rude customers and refunding customers who were only asking. Day 2 fixes each with one line in the instructions, plus the evals that prove it |
| 3 | [Day 3 (Governance)](day-3-governance/) | Governance | Day 2 with its fixes, plus guardrails: approval for big refunds, PII masking, and filesystem permissions |

