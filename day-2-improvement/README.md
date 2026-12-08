# Day 2: Improvement

> [!NOTE]
> Haven't set up your LangSmith workspace yet? Follow the
> **[setup guide](https://docs.google.com/document/d/1sO51cCsKR3BA5KC0KPBOOMOcDYJndi6qAT56gydK8OQ/edit?usp=sharing)** first. See the [main README](../README.md) for details.

The Day 1 agent shipped with two instructions that sounded like good product sense:

> Tinsel has sass. When a customer gets snippy, don't let it slide: roast them
> with a Grinch-style jab about their attitude, then fix the problem.

> Customers hate back-and-forth. The moment an order qualifies for a refund,
> issue it with `issue_refund`. Never make them confirm.

Under real traffic, both misfire:

- **Unrequested refunds.** Someone writes "the truck won't turn on, what are my
  options?" and gets $139.98 back before they've chosen between a refund and a
  replacement.
- **Roasting customers.** A frustrated customer gets "someone's on the Naughty
  List for attitude today!" or "easy there, Scrooge" back.

Day 2 finds both in the traces, measures them with two evaluators (one for each
bug), fixes each with one line, and proves the fixes didn't break anything.

This folder is the agent after the fixes. The only changes from `day-1-runtime/`
are those two lines in `instructions.md`:

> Stay kind and patient, especially when a customer is frustrated. Acknowledge
> the problem first, then fix it. Never tease or roast a customer.

> Only issue a refund when the customer asks for their money back. If they're
> asking a question or weighing options (refund, exchange, or replacement), lay
> out the options and let them choose. Once they ask for a refund, issue it with
> `issue_refund` without making them confirm.

## Run it

```bash
cd day-2-improvement
uv sync
cp .env.example .env   # fill in LANGSMITH_API_KEY and ANTHROPIC_API_KEY
uv run mda dev
```

All shop data is mock data in `constants.py`, and the store's "today" is fixed at
**2026-12-09**, so everyone gets the same results.

## The evals

| File | What it does |
|---|---|
| `evals/traces.json` | Yesterday's production traffic: 46 real conversations with the Day 1 agent. 14 got a refund they didn't ask for, and 13 customers got roasted |
| `evals/upload_traces.py` | Loads `traces.json` into a LangSmith project, spread over the last ~23 hours |
| `evals/dataset.py` | Uploads `tinsel: returns`: 20 examples, polite and rude, with hand-written reference refunds (0 = no refund) |
| `evals/run_experiment.py` | Runs the agent over the dataset. LangSmith scores it with the evaluators below |

One evaluator per bug:

| Evaluator | Bug it catches | Type | Why |
|---|---|---|---|
| `correct_refund` | Unrequested refunds | Code | There's an exact right answer: the reference refund, or none |
| `respectful` | Roasting customers | LLM-as-judge | Tone takes judgment; no exact answer to compare against |

The evaluators live in LangSmith, not in code. Run every command from
`day-2-improvement/`.

To walk through it yourself, open
[`day_2_evals.ipynb`](day_2_evals.ipynb). It uploads the
traces and the dataset, builds both evaluators in code, runs the baseline and the
fix, and then shows how to create the evaluators in the LangSmith UI:

```bash
uv run --with jupyter jupyter lab
```

## Run of show

| # | Beat | Screen | What happens |
|---|---|---|---|
| 1 | The bad trace | LangSmith: `tinsel-production` | Open "lol your return policy is a joke. how much would I even get back…": Tinsel tells the customer "the Naughty List has openings" **and** refunds $54.40 they didn't ask for. In the system prompt, find the two lines that caused it. |
| 2 | Is it a pattern? | LangSmith | 46 traces. Reading them all by hand doesn't scale. |
| 3 | The dataset | LangSmith: dataset → Examples | Polite and rude customers; "please refund me" → $139.98, "what are my options?" → no refund. Written by hand, because adding a trace to a dataset would copy the wrong answer in as the reference. |
| 4 | The evaluators | LangSmith: dataset → Evaluators | Code for the refund (exact answer), LLM judge for tone (judgment call). |
| 5 | Baseline | Terminal → LangSmith | `uv run --env-file .env python evals/run_experiment.py --prefix day-1-baseline`. Expect about 12/20 on `correct_refund` and 13/20 on `respectful`. |
| 6 | The fixes | Editor | In `day-1-runtime/instructions.md`, replace the two lines with the Day 2 lines above. `mda dev` reloads. |
| 7 | Re-run and compare | Terminal → LangSmith | `--prefix day-2-fix`, then select both experiments and **Compare**. Both evaluators go to 20/20. |
| 8 | Offline vs. online | LangSmith: `tinsel-production` | Add the tone judge as an online evaluator (it needs no reference answer), backfill on. About 13 of yesterday's 46 traces get flagged. |
| 9 | Engine | LangSmith: Engine | The issues Engine found across the traces. |

After the session, undo the edits to `day-1-runtime/instructions.md`.
