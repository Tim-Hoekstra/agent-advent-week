# Day 1: Runtime

> [!NOTE]
> Haven't set up your LangSmith workspace yet? Follow the
> **[setup guide](https://docs.google.com/document/d/1sO51cCsKR3BA5KC0KPBOOMOcDYJndi6qAT56gydK8OQ/edit?usp=sharing)** first. See the [main README](../README.md) for details.

Meet **Tinsel**, head elf of the returns desk at Tinsel & Twig Toys (a made-up
toy shop) in the middle of the holiday rush. Tinsel is a standard Managed
Agent that looks up orders, issues refunds by the store's return policy, offers
exchanges, remembers store-wide lessons, and posts a nightly backlog summary to
Slack.

Most of the agent is declared by *where a file sits* in the project, not by
wiring it up in code.

## Run it

```bash
cd day-1-runtime
uv sync
```

Create a `.env` file with your keys:

```bash
LANGSMITH_API_KEY=...
ANTHROPIC_API_KEY=...
```

Then start the dev server, or deploy:

```bash
uv run mda dev      # local
uv run mda deploy   # LangSmith, plus Slack
```

All shop data is mock data in `constants.py`, and the store's "today" is fixed at
**2026-12-09**, so everyone gets the same results.

## The pieces

### Agent: `agent.py`

The whole definition: a name, a model, and four tools. Everything below is
picked up from the folder layout, so this file stays a few lines long.

### Tools: `tools/store.py`

Plain Python functions the agent can call: `lookup_order`, `check_inventory`,
`issue_refund`, and `list_return_requests`. They read and write the mock shop
in `constants.py` (12 orders, inventory, and 8 open return requests).

### Instructions: `instructions.md`

The system prompt. It sets Tinsel's voice, how to help a customer, what's safe
to remember, and how to run a backlog sweep.

### Skills: `skills/return-policy/`

The return policy, with the windows, refund math, and worked examples. Tinsel
only loads it when a customer asks about a return, refund, or exchange, so the
policy doesn't sit in every prompt.

### Memory: `memory.py`

One shared layer at `/memories/agent/`, stored in Context Hub. Every
conversation can read it. The instructions limit it to store-wide lessons and
never anything about a specific customer.

### Identity: `identity.py`

Who may call the deployment. Callers authenticate with a LangSmith API key, and
each gets their own private threads.

### Channels: `channels/slack.py`

DM Tinsel or @mention it in Slack. There's no Slack app to create and no tokens:
on the first `mda deploy`, the CLI prints an authorization link.

### Schedules: `schedules/nightly_backlog_sweep.py`

Every night at 10pm Pacific, Tinsel sweeps the return backlog and posts a summary
to Slack without issuing refunds. The file name is the schedule name. To post to
your own channel, change `conversation_id`. Don't deploy schedule changes with
`--no-wait`: it skips schedule sync.

## Things to try

| Ask Tinsel | Expected |
|---|---|
| "Can I return TT-1004? We opened it but the kids don't like it." | Opened: $64.00 minus a 15% restocking fee = **$54.40** |
| "My monster truck from TT-1003 won't turn on." | Defective: item plus shipping = **$139.98** |
| "Returning the dollhouse from TT-1002, still sealed." | Holiday extension applies: **$249.00** |
| "Can I swap my pink karaoke mic (TT-1009) for blue?" | Exchange, no refund |
| "Sweep the returns backlog." | A report on all 8 open requests, no refunds |

## What's next

Tinsel works, but two lines in `instructions.md` that sound like good product
sense misbehave under real traffic. [Day 2](../day-2-improvement/) finds them in
the traces, measures them with evals, and fixes them.
