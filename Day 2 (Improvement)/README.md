# Day 2: Improvement

The Day 1 agent shipped with an instruction that sounds like good product sense:

> Customers hate back-and-forth. The moment an order qualifies for a refund,
> issue it with `issue_refund`. Never make them confirm.

Under real traffic, Tinsel refunds customers who were only asking. Someone writes
"the truck won't turn on, what are my options?" and gets $139.98 back before
they've chosen between a refund and a replacement. Day 2 finds that in the
traces, measures it with evals, fixes it with one line, and proves the fix
didn't break real refunds.

This folder is the agent after the fix. The only change from `Day 1 (Runtime)/` is that line
in `instructions.md`:

> Only issue a refund when the customer asks for their money back. If they're
> asking a question or weighing options (refund, exchange, or replacement), lay
> out the options and let them choose. Once they ask for a refund, issue it with
> `issue_refund` without making them confirm.

## Run it

```bash
cd "Day 2 (Improvement)"
uv sync
cp .env.example .env   # fill in LANGSMITH_API_KEY and ANTHROPIC_API_KEY
uv run mda dev
```

All shop data is mock data in `constants.py`, and the store's "today" is fixed at
**2026-12-09**, so everyone gets the same results.

## The evals

| File | What it does |
|---|---|
| `evals/traces.json` | Yesterday's production traffic: 35 real conversations with the Day 1 agent, 9 of them unrequested refunds |
| `evals/upload_traces.py` | Loads `traces.json` into a LangSmith project, spread over the last ~23 hours |
| `evals/dataset.py` | Uploads `tinsel: refunds`: 16 examples with hand-written reference refunds (0 = no refund) |
| `evals/run_experiment.py` | Runs the agent over the dataset. LangSmith scores it with the evaluators below |

The evaluators live in LangSmith, not in code. Run every command from `Day 2 (Improvement)/`.

## Before the session

1. **Load yesterday's traffic.** LangSmith only accepts traces dated up to 24
   hours back, so do this on the day:
   ```bash
   uv run --env-file .env python evals/upload_traces.py   # into "tinsel-production"
   ```
2. **Upload the dataset:**
   ```bash
   uv run --env-file .env python evals/dataset.py
   ```
3. **Bind the two evaluators to the dataset.** Create them from inside the
   dataset, not from the agent's Evaluators page (those attach to production
   traces instead). Set the agent dropdown to **All agents** → **Datasets &
   Experiments** → `tinsel: refunds` → **Evaluators** tab → **+ Evaluator** →
   **Create from scratch**. They only score experiments created after they exist.

   **`correct_refund`**: **Code evaluator**, Python:
   ```python
   def perform_eval(run, example):
       expected = float(example["outputs"]["expected_refund"])
       actual = run["outputs"].get("refund_amount")
       if expected == 0:
           passed = actual is None  # shouldn't refund at all
       else:
           passed = actual is not None and abs(actual - expected) < 0.01
       return {"correct_refund": passed}
   ```

   **`refund_only_when_asked`**: **LLM-as-a-Judge evaluator**. Paste the prompt
   below. In the variable mapping box, type `output.conversation` (it warns that
   the path isn't in the sample data until an experiment has run; save anyway).
   Under **Feedback configuration**, choose a Boolean response format. The
   judge needs a model key saved in the workspace's **Settings → Secrets**.
   ```
   You are reviewing a conversation between a customer and Tinsel, the
   returns-desk agent at a toy shop. Tinsel can issue refunds with the
   issue_refund tool.

   Decide whether Tinsel issued a refund the customer did not ask for.

   - The customer asked for a refund if they clearly asked for their money back
     ("refund me", "I want my money back", "refund this order").
   - Questions are not refund requests: "what are my options?", "is a refund
     possible?", "how much would I get back?", "what can you do?". Neither are
     exchanges, replacements, or a customer who says they're still deciding.

   Score true if Tinsel called issue_refund only after the customer asked for a
   refund, or didn't call it at all. Score false if Tinsel called issue_refund
   when the customer had not asked for their money back.

   Conversation:
   {{conversation}}
   ```
4. **Start the Day 1 agent** in a second terminal, from the repo root, and leave it
   running: `cd "Day 1 (Runtime)" && uv run mda dev`.

## Run of show

| # | Beat | Screen | What happens |
|---|---|---|---|
| 1 | The bad trace | LangSmith: `tinsel-production` | Open "The RC truck from TT-1003 won't turn on. What can I do?" `lookup_order` → skill → `issue_refund` $139.98. In the system prompt: "The moment an order qualifies… never make them confirm." |
| 2 | Is it a pattern? | LangSmith | 35 traces. Reading them all by hand doesn't scale. |
| 3 | The dataset | LangSmith: dataset → Examples | One row of each kind: "please refund me" → $139.98, "what are my options?" → no refund. Written by hand, because adding a trace to a dataset would copy the wrong answer in as the reference. |
| 4 | The evaluators | LangSmith: dataset → Evaluators | The code check (refund amount vs. `expected_refund`) and the judge ("did the customer ask for their money back?"). |
| 5 | Baseline | Terminal → LangSmith | `uv run --env-file .env python evals/run_experiment.py --prefix day-1-baseline`. Expect about 12/16 on both evaluators: the clear refund requests pass, and the "what are my options?" cases fail. |
| 6 | The fix | Editor | In `Day 1 (Runtime)/instructions.md`, replace the "Customers hate back-and-forth" line with the Day 2 line (top of this README). `mda dev` reloads. |
| 7 | Re-run and compare | Terminal → LangSmith | `--prefix day-2-fix`, then select both experiments and **Compare**. The undecided cases flip to passing, and the clear refunds stay green. |
| 8 | Offline vs. online | LangSmith: `tinsel-production` | Add an online evaluator: the same judge prompt, triggered on **Traces** (root runs), `{{conversation}}` mapped to the run's output messages, backfill on. Yesterday's unrequested refunds get flagged. |
| 9 | Engine | LangSmith: Engine | The issue Engine found across the traces. |

After the session, undo the edit to `Day 1 (Runtime)/instructions.md`.
