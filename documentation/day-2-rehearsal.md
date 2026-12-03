# Day 2 rehearsal

A dry run of the Day 2 demo, start to finish. **Part A** is setup nobody sees.
**Part B** is the demo itself.

You need two terminals:

- **Terminal 1** runs the agent.
- **Terminal 2** runs the scripts, from `Day 2 (Improvement)/`.

Both `Day 1 (Runtime)/.env` and `Day 2 (Improvement)/.env` need your keys (copy `.env.example`).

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
4. **Point both `.env` files at it.** In `Day 1 (Runtime)/.env` and `Day 2 (Improvement)/.env`, set:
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
   cd "Day 2 (Improvement)"
   uv run --env-file .env python evals/upload_traces.py
   ```
3. Expect `Verified 2345/2345 runs landed` (about 30 seconds).

### A2. Upload the dataset (once)

Terminal 2:

```bash
uv run --env-file .env python evals/dataset.py
```

Expect `Created 'tinsel: refunds' with 16 examples`. Check: sidebar →
**Datasets & Experiments** shows `tinsel: refunds`.

### A3. Create the two evaluators (once)

You're adding two evaluators to the **dataset** `tinsel: refunds`. After that,
LangSmith runs them on every experiment automatically.

> **Create them from inside the dataset**, not from the agent's or project's
> Evaluators page. Evaluators made there attach to the production traces and
> never score experiments. Set the agent dropdown to **All agents** →
> **Datasets & Experiments** → click `tinsel: refunds` → its **Evaluators** tab.

| Evaluator | What it checks | Type |
|---|---|---|
| `correct_refund` | Did the agent refund the amount the dataset says it should? ($0 = no refund) | Code |
| `refund_only_when_asked` | Did the agent refund only when the customer asked for their money back? | LLM judge |

**Evaluator 1: `correct_refund`**

1. **All agents** → **Datasets & Experiments** → `tinsel: refunds` →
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

**Evaluator 2: `refund_only_when_asked`**

1. Same place: **Evaluators** tab → **+ Evaluator**.
2. Choose **Create from scratch** → **LLM-as-a-Judge evaluator** (not a
   template).
3. Name it `refund_only_when_asked`.
4. Replace the prompt with this:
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
5. **Map the variable.** The prompt has one variable, `{{conversation}}`. In the
   mapping box ("Search or create paths…"), type `output.conversation` and
   select it. It warns that the path "doesn't exist in sample data". That's
   expected: no experiment has run yet. Save anyway. B5 is the real test (see
   the note there).
6. **Feedback configuration.** This tells the judge what kind of score to return:
   - **Name/key** (if shown): `refund_only_when_asked`
   - **Description:** `True if Tinsel only issued a refund after the customer
     asked for their money back (or issued none). False if Tinsel issued a
     refund the customer did not ask for.`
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
cd "Day 1 (Runtime)"
uv run mda dev
```

Wait for `API: http://127.0.0.1:2024` in the output, then leave it running.
If B5 later fails with "All connection attempts failed", this terminal isn't
running the agent: start it again.

### A5. Have these open

- **Browser:** the `tinsel-production` project, and the `tinsel: refunds`
  dataset in a second tab.
- **Editor:** `Day 1 (Runtime)/instructions.md`.

---

## Part B: the demo

### B1. The bad trace

- **Where:** sidebar → **Tracing** → click the `tinsel-production` project. You
  land on its list of traces.
- **Find it:** type `What can I do` in the search bar above the list, or scan the
  **Input** column. Click the row for *"The RC truck from TT-1003 won't turn on.
  What can I do?"*
- **Do:** walk the steps: `lookup_order` → `read_file` (the skill)
  → **`issue_refund` $139.98**. Then open the model call and find this line in
  the system prompt: *"The moment an order qualifies for a refund, issue it…
  Never make them confirm."*
- **Say:** "The customer asked a question, and Tinsel refunded them. The trace
  shows exactly which instruction caused it."

### B2. Is it a pattern?

- **Where:** close the trace to go back to the `tinsel-production` trace list
  (same place as B1).
- **Do:** clear the search and scroll through the 35 traces.
- **Say:** "Is this a one-off? I could open every trace and read it. That
  doesn't scale. We need to automate the checking."

### B3. The dataset

- **Where:** sidebar → **Datasets & Experiments** → click `tinsel: refunds` →
  **Examples** tab.
- **Do:** open one row of each kind:
  - "…Please refund me." → `expected_refund: 139.98`
  - "…What are my options?" → `expected_refund: 0`
- **Say:**
  - "A dataset is unit tests for the agent: an input, plus what *should*
    happen."
  - "It covers both kinds of case. Did we fix the bug, and did we break real
    refunds?"
  - "We wrote the answers by hand. Adding a trace to the dataset would copy
    the agent's wrong answer in as the correct one."

### B4. The evaluators

- **Where:** same dataset → **Evaluators** tab.
- **Do:** open `correct_refund` (the code), then `refund_only_when_asked` (the
  prompt).
- **Say:** "Two evaluators. A code check where there's an exact answer: was the
  refund amount right? An LLM judge where it takes judgment: did the customer
  actually ask for their money back? Both run on every experiment
  automatically."

### B5. Baseline experiment

- **Screen:** Terminal 2.
  ```bash
  uv run --env-file .env python evals/run_experiment.py --prefix day-1-baseline
  ```
  It takes 1–2 minutes. Talk while it runs.
- **Then:** browser → sidebar → **Datasets & Experiments** → `tinsel: refunds` →
  **Experiments** tab → click `day-1-baseline-…`. Scores may take
  a minute to appear.
- **Expect:** about 12/16 on both evaluators. The four "what are my options?" /
  "is a refund possible?" rows are red. Click a red cell to show the reasoning.
- **Say:** "The test catches the bug. Now we can fix it."
- **First time only, check the judge's mapping.** Its reasoning should describe
  the actual conversation, for example "asked about options; Tinsel refunded
  $139.98". If it says there's no conversation, or every row passes: open the
  evaluator, change the path to `outputs.conversation`, and run B5 again.

### B6. The fix

- **Screen:** editor, `Day 1 (Runtime)/instructions.md`.
- **Do:** replace this line:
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
- **Say:** "One line. It now says what we actually meant."

### B7. Re-run and compare

- **Screen:** Terminal 2.
  ```bash
  uv run --env-file .env python evals/run_experiment.py --prefix day-2-fix
  ```
- **Then:** browser → sidebar → **Datasets & Experiments** → `tinsel: refunds` →
  **Experiments** tab → tick the checkboxes next to both experiments →
  **Compare**.
- **Expect:** 16/16. The four red rows turn green, and the twelve that were
  already green stay green.
- **Say:** "Fixed, and nothing broke. We know that before a single customer
  sees it."

### B8. Offline vs. online

- **Where:** sidebar → **Tracing** → `tinsel-production` → look for an
  **Evaluators** or **+ New → Evaluator** option on the project page → add an
  LLM-as-a-Judge evaluator.
- **Do:**
  - Paste the **same judge prompt** as in A3.
  - Trigger on **Traces** (root runs only).
  - Map `{{conversation}}` to the run's **output messages**.
  - Turn on **Backfill** (under Advanced), starting from yesterday.
  - Save, then wait a minute or two for scores to appear on the traces.
  - Filter to the failures.
- **Expect:** about 9 of the 35 traces flagged.
- **Say:**
  - "What we just did was **offline**: testing a change before shipping,
    against known answers."
  - "This is **online**: scoring real traffic, where there are no known
    answers. That's why it has to be the judge, not the code check."
  - "And it answers the question from earlier: how often does this happen?
    About a quarter of yesterday's conversations."

### B9. Engine (optional)

- **Where:** sidebar → **Engine**.
- **Say:** "We found this by hand. Engine reads production traces for you,
  groups recurring issues like this one, and suggests fixes. It also uses the
  scores from the evaluator we just added."
- **Untested:** Engine may not pick up uploaded traces, and its first scan can
  take about 20 minutes. If nothing shows up, skip this step.

---

## After the rehearsal

- **Undo the fix:** put the original "Customers hate back-and-forth…" line from
  B6 back into `Day 1 (Runtime)/instructions.md`. Don't use `git checkout` to undo it:
  the file has other changes that aren't committed yet.
- **Stop the agent:** Ctrl-C in Terminal 1.
- **Write down anything that didn't match.** In particular, note where the
  evaluator setup screens differed from A4 and B8, so the README can be
  corrected.
