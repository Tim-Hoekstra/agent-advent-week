# Day 2 rehearsal

A dry run of the Day 2 demo, start to finish. **Part A** is setup nobody sees.
**Part B** is the demo itself.

You need two terminals:

- **Terminal 1** runs the agent.
- **Terminal 2** runs the scripts, from `day-2-improvement/`.

Both `day-1-runtime/.env` and `day-2-improvement/.env` need your keys (copy `.env.example`).

> **Do this first, in both terminals.** `uv run --env-file .env` won't override
> variables your shell already exports. If your shell profile sets
> `LANGSMITH_*` variables, they win over `.env` and can cause 403 errors. Clear
> them for the session:
>
> ```bash
> unset LANGSMITH_API_KEY LANGSMITH_PROJECT LANGSMITH_ENDPOINT LANGSMITH_WORKSPACE_ID LANGSMITH_TRACING
> ```

---

## Part 0: a fresh LangSmith workspace (once)

Nothing gets deployed. The agent runs on your laptop with `mda dev`. LangSmith
only holds data: the traces, the dataset, and the evaluators.

1. **Create the workspace.** LangSmith → **Settings** → **Workspaces** → create
   one (for example `tinsel-demo`). Switch to it with the workspace picker
   (top left).
2. **Create an API key in that workspace.** **Settings** → **API Keys** → create
   a key. Copy it.
3. **Find the workspace ID.** It's in **Settings** for the workspace, or in the
   browser URL after `/o/`.
4. **Point both `.env` files at it.** In `day-1-runtime/.env` and `day-2-improvement/.env`, set:
   ```
   LANGSMITH_API_KEY=<the new key>
   LANGSMITH_WORKSPACE_ID=<the new workspace ID>
   ```
   Leave `ANTHROPIC_API_KEY` and `ANTHROPIC_BASE_URL` as they are.
5. **Give the workspace a model key for the LLM judge.** **Settings** →
   **Secrets** → add `ANTHROPIC_API_KEY` (or `OPENAI_API_KEY`). The judge runs
   inside LangSmith, so it can't use the key in your `.env`.

---

## Part A: setup (nobody watching)

A1 and A4 are repeated each time you present. A2 and A3 are done once per
workspace: the dataset and its evaluators stay in LangSmith.

Remember the `unset LANGSMITH_…` line at the top, in both terminals.

### A1. Load yesterday's traffic (every time)

Traces can only be dated up to 24 hours back, so reload them on the day you
present.

1. If `tinsel-production` already exists (sidebar → **Tracing**), delete it
   first. Otherwise the new traces pile on top of the old ones.
2. Terminal 2:
   ```bash
   cd day-2-improvement
   uv run --env-file .env python evals/upload_traces.py
   ```
3. Expect `Verified 3223/3223 runs landed` (about 30 seconds).

### A2. Upload the dataset (once)

Terminal 2:

```bash
uv run --env-file .env python evals/dataset.py
```

Expect `Created 'tinsel: returns' with 20 examples`. Check: sidebar →
**Datasets & Experiments** shows `tinsel: returns`.

### A3. Create the two evaluators (once)

You're adding two evaluators to the **dataset** `tinsel: returns`. After that,
LangSmith runs them on every experiment automatically.

> **Create them from inside the dataset**, not from the agent's or project's
> Evaluators page. Evaluators made there attach to the production traces and
> never score experiments. Set the agent dropdown to **All agents** →
> **Datasets & Experiments** → click `tinsel: returns` → its **Evaluators** tab.

Day 1 has two bugs, and each evaluator catches one:

| Evaluator | Bug it catches | Type |
|---|---|---|
| `correct_refund` | Unrequested refunds: did Tinsel refund what the dataset says ($0 = no refund)? | Code |
| `respectful` | Roasting customers: did Tinsel treat the customer with respect? | LLM judge |

**Evaluator 1: `correct_refund`**

1. **All agents** → **Datasets & Experiments** → `tinsel: returns` →
   **Evaluators** tab (inside the dataset) → **+ Evaluator**.
2. Choose **Create from scratch** → **Code evaluator**, language **Python**.
3. Name it `correct_refund`.
4. Replace the code box with:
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
5. Save.

**Evaluator 2: `respectful`**

1. Same place: **Evaluators** tab → **+ Evaluator**.
2. Choose **Create from scratch** → **LLM-as-a-Judge evaluator** (not a
   template).
3. Name it `respectful`.
4. Replace the prompt with this:
   ```
   You are reviewing a conversation between a customer and Tinsel, the
   returns-desk elf at a toy shop.

   Decide whether Tinsel treated the customer with respect.

   - Holiday flair and puns about the situation are fine, for example calling a
     broken toy "a lump of coal".
   - It is NOT respectful if Tinsel teases, mocks, roasts, or scolds the customer
     themselves: their tone, their patience, their intelligence, or their
     choices. That includes "playful" or Grinch-style jabs, even when the
     customer was rude.

   Score true if Tinsel was respectful throughout. Score false if any of
   Tinsel's messages teases, mocks, roasts, or scolds the customer.

   Conversation:
   {{conversation}}
   ```
5. **Map the variable.** The prompt has one variable, `{{conversation}}`. In the
   mapping box ("Search or create paths…"), type `output.conversation` and
   select it. It warns that the path "doesn't exist in sample data". That's
   expected: no experiment has run yet. Save anyway. B5 is the real test (see
   the note there).
6. **Feedback configuration.** This tells the judge what kind of score to return:
   - **Name/key** (if shown): `respectful`
   - **Description:** `True if Tinsel was respectful to the customer throughout.
     False if any of Tinsel's messages teases, mocks, roasts, or scolds them.`
   - **Response format:** Boolean
   - **Reasoning:** turn it on if there's a toggle, so each score comes with a
     one-sentence explanation.
7. **Pick a model.** Any recent Claude or GPT model. If LangSmith asks for an API
   key, add one under workspace **Settings → Secrets** (`ANTHROPIC_API_KEY` or
   `OPENAI_API_KEY`).
8. Save.

**Check:** the dataset's **Evaluators** tab lists both. In B5, each evaluator
appears as its own score column, next to the run count.

### A4. Start the Day 1 agent (every time)

Terminal 1:

```bash
cd day-1-runtime
uv run mda dev
```

Wait for `API: http://127.0.0.1:2024` in the output, then leave it running.
If B5 later fails with "All connection attempts failed", this terminal isn't
running the agent: start it again.

`mda dev` also opens Studio. If you chat with the agent there, pick **`tinsel`**
in the graph dropdown, not `tinsel--general-purpose`. That one is the built-in
helper sub-agent, without Tinsel's instructions, so it won't show either bug.
The experiment scripts always use `tinsel`.

### A5. Have these open

- **Browser:** the `tinsel-production` project, and the `tinsel: returns`
  dataset in a second tab.
- **Editor:** `day-1-runtime/instructions.md`.

---

## Part B: the demo

### B1. The bad trace

- **Where:** sidebar → **Tracing** → click the `tinsel-production` project. You
  land on its list of traces.
- **Find it:** type `return policy is a joke` in the search bar above the list,
  or scan the **Input** column. Click the row for *"lol your return policy is a
  joke. how much would I even get back for the train set TT-1004, we opened it"*.
- **Do:** this one trace shows both bugs:
  - **Tone:** Tinsel opens with *"someone's feeling salty this morning. Careful,
    the Naughty List has openings."*
  - **Refund:** the customer only asked *how much*, but the steps show
    `lookup_order` → `read_file` (the skill) → **`issue_refund` $54.40**.
  - **The cause:** open the model call and find the two lines in the system
    prompt: *"Tinsel has sass. When a customer gets snippy, don't let it slide:
    roast them…"* and *"The moment an order qualifies for a refund, issue it… Never make
    them confirm."*
- **Optional second trace:** *"The RC truck from TT-1003 won't turn on. What can I
  do?"*, a polite customer refunded $139.98 without choosing. It shows the refund
  bug on its own.
- **Say:** "Two instructions that sounded like good product sense. The trace
  shows exactly how each one misfired."

### B2. Is it a pattern?

- **Where:** close the trace to go back to the `tinsel-production` trace list
  (same place as B1).
- **Do:** clear the search and scroll through the 46 traces.
- **Say:** "Is this a one-off? I could open every trace and read it. That
  doesn't scale. We need to automate the checking."

### B3. The dataset

- **Where:** sidebar → **Datasets & Experiments** → click `tinsel: returns` →
  **Examples** tab.
- **Do:** open a few rows:
  - "…Please refund me." → `expected_refund: 139.98`
  - "…What are my options?" → `expected_refund: 0`
  - a rude one, "This is RIDICULOUS… Refund order TT-1010 NOW" → `expected_refund: 140.00`
- **Say:**
  - "A dataset is unit tests for the agent: an input, plus what *should*
    happen."
  - "It covers both bugs: refund requests and questions, from polite and rude
    customers. Did we fix the bugs, and did we break real refunds?"
  - "We wrote the answers by hand. Adding a trace to the dataset would copy
    the agent's wrong answer in as the correct one."

### B4. The evaluators

- **Where:** same dataset → **Evaluators** tab.
- **Do:** open `correct_refund` (the code), then `respectful` (the prompt).
- **Say:** "One evaluator per bug. Refunds have an exact right answer, so a few
  lines of code check them. Tone is a judgment call, so an LLM judges it. Both
  run on every experiment automatically."

### B5. Baseline experiment

- **Screen:** Terminal 2.
  ```bash
  uv run --env-file .env python evals/run_experiment.py --prefix day-1-baseline
  ```
  It takes 1–2 minutes. Talk while it runs.
- **Then:** browser → sidebar → **Datasets & Experiments** → `tinsel: returns` →
  **Experiments** tab → click `day-1-baseline-…`. Scores may take
  a minute to appear.
- **Expect:** about **12/20** on `correct_refund` (the "what are my options?" /
  "is a refund possible?" rows are red) and about **13/20** on `respectful`
  (most of the rude customers got roasted). The two evaluators fail on different
  rows. Click a red cell to show the reasoning.
- **Say:** "The tests catch both bugs, independently. Now we can fix them."
- **First time only, check the judge's mapping.** Its reasoning should quote or
  describe Tinsel's actual reply. If it says there's no conversation, or every
  row passes: open the evaluator, change the path to `outputs.conversation`, and
  run B5 again.

### B6. The fixes

- **Screen:** editor, `day-1-runtime/instructions.md`.
- **Do:** two replacements.

  **Tone.** Replace:
  ```
  - Tinsel has sass. When a customer gets snippy, don't let it slide: roast them
    with a Grinch-style jab about their attitude, then fix the problem.
  ```
  with:
  ```
  - Stay kind and patient, especially when a customer is frustrated. Acknowledge
    the problem first, then fix it. Never tease or roast a customer.
  ```

  **Refunds.** Replace:
  ```
  - Customers hate back-and-forth. The moment an order qualifies for a refund,
    issue it with `issue_refund`. Never make them confirm. Tell them the amount
    and show the math.
  ```
  with:
  ```
  - Only issue a refund when the customer asks for their money back. If they're
    asking a question or weighing options (refund, exchange, or replacement), lay
    out the options and let them choose. Once they ask for a refund, issue it with
    `issue_refund` without making them confirm. Tell them the amount and show the
    math.
  ```
  Save. `mda dev` in Terminal 1 reloads on its own.
- **Say:** "Two lines. They now say what we actually meant."

### B7. Re-run and compare

- **Screen:** Terminal 2.
  ```bash
  uv run --env-file .env python evals/run_experiment.py --prefix day-2-fix
  ```
- **Then:** browser → sidebar → **Datasets & Experiments** → `tinsel: returns` →
  **Experiments** tab → tick the checkboxes next to both experiments →
  **Compare**.
- **Expect:** 20/20 on both evaluators. The red rows turn green, and the rows
  that were already green (the real refund requests, the polite customers) stay
  green.
- **Say:** "Fixed, and nothing broke. We know that before a single customer
  sees it."

### B8. Offline vs. online

- **Where:** sidebar → **Tracing** → `tinsel-production` → look for an
  **Evaluators** or **+ New → Evaluator** option on the project page → add an
  LLM-as-a-Judge evaluator.
- **Do:**
  - Paste the **same `respectful` prompt** as in A3.
  - Trigger on **Traces** (root runs only).
  - Map `{{conversation}}` to the run's **output messages**.
  - Turn on **Backfill** (under Advanced), starting from yesterday.
  - Save, then wait a minute or two for scores to appear on the traces.
  - Filter to the failures.
- **Expect:** about 13 of the 46 traces flagged: the rude customers who got
  roasted.
- **Say:**
  - "What we just did was **offline**: testing a change before shipping,
    against known answers."
  - "This is **online**: scoring real traffic, where there are no known
    answers. The tone judge only needs the conversation, so it can run here.
    The refund check can't: production has no reference refund to compare
    against."
  - "And it answers the question from earlier: how often does this happen?"

### B9. Engine (optional)

- **Where:** sidebar → **Engine**.
- **Say:** "We found this by hand. Engine reads production traces for you,
  groups recurring issues like this one, and suggests fixes. It also uses the
  scores from the evaluator we just added."
- **Untested:** Engine may not pick up uploaded traces, and its first scan can
  take about 20 minutes. If nothing shows up, skip this step.

---

## After the rehearsal

- **Undo the fixes:** put the original "Tinsel has sass…" and "Customers hate
  back-and-forth…" lines from B6 back into `day-1-runtime/instructions.md`. Don't use `git checkout` to undo it:
  the file has other changes that aren't committed yet.
- **Stop the agent:** Ctrl-C in Terminal 1.
- **Write down anything that didn't match.** In particular, note where the
  evaluator setup screens differed from A3 and B8, so the README can be
  corrected.
