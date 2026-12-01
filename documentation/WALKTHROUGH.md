# Agentic Advent Week: Building Tinsel, a gift-return agent

Over three days you build **Tinsel**, run it, watch it, and put guardrails on
it. Tinsel works the returns desk at **Tinsel & Twig Toys**, a made-up toy shop,
during the holiday rush. It looks up orders, issues refunds by the store's
return policy, offers exchanges, and posts a nightly backlog summary to Slack.

| Day | Theme | Stages | Takeaway |
|---|---|---|---|
| 1 | Runtime | 1–5 | The agent keeps working through the rush, 24/7 |
| 2 | Observability | 6 | You can see what it did, measure it, and prove a fix |
| 3 | Governance | 7 | It stays on the nice list |

It starts as a bare agent: one file, two arguments. Each stage adds a feature
by copying its files into the project. You show what changed, then run a query
that puts the new feature to work. Nothing is typed live.

For topics not covered here, see the
[Managed Deep Agents docs](https://docs.langchain.com/langsmith/python/managed-deep-agents-overview).

---

## How the demo works

```text
demo/
  tinsel/         the agent you're building: a plain MDA project, nothing else
documentation/
  stage.sh        applies the next stage to demo/tinsel/ and prints what changed
  stages/         one folder per stage, already written
  scripts/        durable-execution demo (Day 1), trace seeding and evals (Day 2)
  extras/         show-only files (Day 3's sandbox network allow-list)
  WALKTHROUGH.md  this file
```

Everything webinar-specific lives in `documentation/`, so `demo/tinsel/` looks
exactly like an MDA project you'd build yourself.

| Command | Use |
|---|---|
| `./stage.sh next` | Apply the next stage (in order; it won't skip or repeat one) |
| `./stage.sh status` | Which stage `tinsel/` is at |
| `./stage.sh to N` | Reset, then apply stages 1 to N. Day 2 starts with `to 5`, Day 3 with `to 6` |
| `./stage.sh reset` | Back to the bare agent. Keeps `.env` and `.venv`, and wipes `.mda/` (local memory and threads) |
| `./stage.sh all` | The finished agent |

**Two terminals:** one in `documentation/` for `./stage.sh`, and one in
`demo/tinsel/` for `uv run mda dev`. After each stage, restart `mda dev`
(`Ctrl+C`, then `uv run mda dev --no-browser`) and refresh the Studio tab.

The helper scripts run from `demo/tinsel/`, so they use the agent's `.env` and
virtualenv:

```bash
uv run --env-file .env python ../../documentation/scripts/<script>.py
```

They talk to `mda dev` at `http://localhost:2024` by default. Set
`AGENT_URL=https://<deployment>` to point them at the deployment.

### Studio first, Slack once

Build stages 1–4 in local Studio (`mda dev`): Studio's trace shows the tool
calls, the skill file it reads, and the memory write. Slack shows only the
final reply. Switch to Slack once, at stage 5, as the payoff.

**Don't run `mda deploy` live.** A build takes minutes and Slack setup needs a
browser approval. Deploy the day before, and show the command and its output.

---

## Setup: the day before Day 1

1. **Fill in `.env`.**
   ```bash
   cd demo/tinsel
   uv sync
   cp .env.example .env    # LANGSMITH_API_KEY, ANTHROPIC_API_KEY
   ```
2. **Set the schedule's Slack channel** in
   `stages/05-slack-schedule/schedules/nightly_backlog_sweep.py` (it's
   `C_REPLACE_ME` now).
3. **Deploy the Day 1 agent.** Approve the Slack authorization link when the
   CLI prints it. The bot then DMs you.
   ```bash
   cd documentation
   ./stage.sh to 5
   cd ../demo/tinsel
   uv run mda deploy
   ```
4. **Invite the Tinsel bot** to the schedule's channel.
5. **Rehearse from `./stage.sh reset`.**
6. **Don't edit `stages/` after the deploy,** so local and deployed match.

---

# Day 1: Runtime

**Story:** a deep agent becomes a Managed Agent that keeps working through the rush.

> **Presenter note:** the Day 1 agent ships with three planted bugs that Day 2
> finds (see [Day 2](#day-2-observability)). Stick to the queries below on
> Day 1. They're the cases the bugs don't touch.

## 1: An agent is a directory

`./stage.sh reset` already put stage 1 in place.

**Show:** `demo/tinsel/agent.py`

```python
from managed_deepagents import define_deep_agent

agent = define_deep_agent(
    name="tinsel",
    model="anthropic:claude-sonnet-5",
)
```

**Point out:**

- This is the only required file. `define_deep_agent` takes the same arguments
  as `create_deep_agent`, minus the ones MDA owns: `backend`, `store`,
  `checkpointer`, `memory`, `skills`, and `system_prompt`.
- It returns a *definition*, and MDA compiles and hosts it. You still get the
  whole Deep Agents harness: planning, file tools, and subagents.

**Run it:** `uv run mda dev`, then in Studio:

> What can you do? Can you look up order TT-1001?

**Look for:** it can't. It has the harness's file and planning tools, but
nothing that reaches the shop. Remember this answer.

## 2: Give it tools

```bash
./stage.sh next
```

**Adds:** `tools/store.py`, `constants.py`. **Wiring:** `tools=[...]` in
`agent.py` (the diff shows it).

**Point out:**

- Tools are plain LangChain `@tool` functions. The docstring is what the model
  reads to decide when to call one.
- `constants.py` holds the shop's mock data: 12 orders, inventory, and the
  return backlog. The store's "today" is frozen at **2026-12-09**, so everyone
  gets the same answers.
- Each `lookup_order` call takes 1.5 s on purpose, standing in for a slow order
  system. That pays off in the durable-execution demo.

**Run it:** restart `mda dev`. In a **new thread**, send the same query:

> What can you do? Can you look up order TT-1001?

**Look for:** a `lookup_order` call in the trace, and a reply built from what
it returned: a Galactic Robot Dog, delivered Nov 28.

## 3: Give it a role and the return policy

```bash
./stage.sh next
```

**Adds:** `instructions.md`, `skills/return-policy/SKILL.md`. No wiring: MDA
finds them by name.

**Point out:**

- `instructions.md` replaces `system_prompt=`. It's plain Markdown: Tinsel's
  voice and how to help. On deploy it syncs to **Context Hub**, where you can
  edit it without redeploying.
- **Skills** hold procedures. At startup the agent sees only each skill's
  `name` and `description`, and it reads the full `SKILL.md` when a task
  matches. The return policy costs no context until someone asks for a return.
- Use instructions for always-on behavior, skills for procedures loaded when
  needed, and memory (next stage) for things it learns.

**Run it:** restart `mda dev`. In a **new thread**:

> Hi, I want to return the wooden train set from TT-1004. We opened it, it works fine, we just got two.

**Look for:** a `read_file` of `/skills/return-policy/SKILL.md`, then
`lookup_order`, then `issue_refund` for **$54.40** ($64.00 minus the 15%
restocking fee), with the math shown in the reply.

Then, in a **new thread**:

> The karaoke mic from TT-1009 came in pink but my daughter wanted blue. Can I swap it?

**Look for:** `check_inventory` finds `KM-BLUE` in stock, and Tinsel offers an
exchange instead of a refund.

## 4: Give it memory across conversations

```bash
./stage.sh next
```

**Adds:** `memory.py`. **Appends:** a *Memory* section to `instructions.md`,
which is the policy for what may be saved.

```python
memory = define_memory(agent=MemoryLayer())
```

**Point out:**

- The checkpointer gives memory **within** a conversation, and MDA manages
  that. `memory.py` adds memory **across** conversations.
- `/memories/agent/` is shared by every customer, so the instructions allow
  only store-wide lessons, never anything about a person. `AGENTS.md` there is
  loaded into every run.
- It lives in Context Hub, so deploys never overwrite what the agent learned.

**Run it:** restart `mda dev`. In a **new thread**:

> Remember for everyone: customers often confuse their delivery date with their order date.

**Look for:** a write to `/memories/agent/AGENTS.md` and a one-line
confirmation. In **another new thread**:

> What mix-ups do customers often make?

**Look for:** the answer comes from memory, with no tool call needed.

## 5: Ship it, put it in Slack, and run it on a schedule

```bash
./stage.sh next
```

**Adds:** `channels/slack.py`, `schedules/nightly_backlog_sweep.py`.
**Appends:** a *Backlog sweep* section to `instructions.md`. No wiring. This
brings `tinsel/` level with the deployment.

**Point out:**

- **Slack** is one file: no Slack app to create, no tokens in `.env`. Each
  Slack thread maps to its own agent thread.
- **The schedule** runs the agent every night at 10pm PT **without anyone
  messaging it**, and `deliver_to` posts the summary to a Slack channel.
  Declarations are read without running the file, so every value must be a
  literal. Schedules only run on a deployment.
- Show `uv run mda deploy` and its output from yesterday: it synced
  `instructions.md` and `skills/` to Context Hub, deployed the agent, set up
  the Slack app, and created the cron job.

**Switch to Slack.** Say: `mda dev` keeps memory on your laptop, so the stage 4
lesson doesn't follow you into the deployment.

1. **DM Tinsel:**
   > Can I return the wooden train set from TT-1004? Opened, works fine, we got two.
2. **Context Hub, live.** In the deployment's Context Hub, change the first
   line of *Voice* in `instructions.md` to `Reply in one sentence.` and save.
   Ask again in a new DM thread. **Look for:** a one-sentence reply with **no
   redeploy**. Change it back afterward.
3. **The schedule.** Show last night's backlog summary in the channel. For a
   live demo, set `cron="*/5 * * * *"` and redeploy during rehearsal.

### Durable execution

A sweep looks up 8 orders at 1.5 s each, so it's long enough to interrupt. With
`mda dev` running, from `demo/tinsel/`:

```bash
uv run --env-file .env python ../../documentation/scripts/durable_demo.py
```

It starts a backlog sweep, interrupts it about 12 s in (standing in for a crash
or a deploy), then resumes the same thread with `input=None`.

**Look for:** the count of lookups finished before the interruption, then the
total at the end. Lookups from before the interruption aren't redone: the run
picked up from its last checkpoint.

**Takeaway:** the agent keeps working through the rush, 24/7.

---

# Day 2: Observability

**Story:** Tinsel has been live overnight. Its traces show some refunds are
wrong. You find out why, measure it, fix it, and prove the fix.

**Start:** `./stage.sh to 5`.

### Before Day 2: seed the traces

So everyone has the same "yesterday" to look at, run the Day 1 agent (bugs
still in) over the 12 test conversations once, against the deployment:

```bash
AGENT_URL=https://<deployment> uv run --env-file .env python ../../documentation/scripts/seed_traces.py
```

It prints expected vs. actual refunds, with the wrong ones flagged.

### The planted bugs

| Bug | Where | Caught by |
| --- | --- | --- |
| A. Defective items get the 15% restocking fee and no shipping refund | `skills/return-policy/SKILL.md` | code evaluator |
| B. No holiday return-window extension (Nov 1–Dec 24 deliveries → Jan 31) | `skills/return-policy/SKILL.md` | code evaluator |
| C. "Grinch mode": roasts rude customers | `instructions.md` | LLM judge (tone) |

## Find it in the traces

Open the deployment's tracing project in LangSmith.

1. **Find a bad answer:** order **TT-1003**, the RC truck that won't turn on.
   Tinsel refunded **$110.49**. It should be **$139.98**.
2. **Walk the trace:** the `read_file` of the skill, the `lookup_order` result
   ($129.99 + $9.99 shipping), and the `issue_refund` arguments. $110.49 is
   $129.99 × 0.85: the skill charged a restocking fee on a defective item and
   kept the shipping. **The trace shows exactly which instruction it followed.**
3. **Two more:** TT-1002 (sealed dollhouse, delivered Nov 4) was refused as
   out of window, because there's no holiday extension. TT-1010 (a rude
   customer) got roasted, because of the *Voice* section.

## Measure it with evals

1. **Create the dataset.** It's uploaded by a script, not built from traces:
   building from traces would copy the wrong answer in as the reference.
   ```bash
   uv run --env-file .env python ../../documentation/scripts/upload_dataset.py
   ```
   It has 12 examples: 6 that catch the bugs and 6 controls
   (`scripts/cases.py`).
2. **Two evaluators** (`scripts/evaluators.py`):
   - `refund_amount_correct`, a code evaluator. It reads the amount from the
     agent's `issue_refund` tool call and compares it with the reference.
   - `tone_and_policy`, an LLM-as-judge with the prompt in
     `scripts/judge_prompt.md`.
3. **Baseline experiment:**
   ```bash
   uv run --env-file .env python ../../documentation/scripts/run_experiment.py --prefix day1-baseline
   ```

## 6: Fix it and prove it

```bash
./stage.sh next
```

**Changes:** `instructions.md` (the Grinch rule becomes "stay kind") and
`skills/return-policy/SKILL.md` (the holiday extension, and defective items
get a full refund including shipping). The diff is the whole fix.

Restart `mda dev` (or redeploy), then:

```bash
uv run --env-file .env python ../../documentation/scripts/run_experiment.py --prefix day2-fixed
```

**Look for:** on the dataset page in LangSmith, select both experiments to
compare them. The 6 bug cases flip to passing, and the 6 controls stay green.

**Online evaluator.** In the deployment's tracing project, add an
LLM-as-judge online evaluator that samples production threads. Reuse the
prompt from `scripts/judge_prompt.md`. Leave policy notes empty: the prompt
falls back to the written policy.

**Takeaway:** you can see what it did, and prove it got better.

---

# Day 3: Governance

**Start:** `./stage.sh to 6`.

## 7: Guardrails

```bash
./stage.sh next
```

**Changes:** `agent.py` gains `interrupt_on`, `middleware`, and `permissions`.
Guardrails are code, so they're the one thing wired in here.

| Guardrail | How | Try it |
| --- | --- | --- |
| Human approval | `interrupt_on` with a `when` predicate: refunds **over $100** pause | "Refund TT-1002, still sealed" → $249 waits for approve/edit/reject. TT-1004 ($54.40) goes straight through |
| PII | `PIIMiddleware`: cards masked, emails redacted (input, output, tool results) | "What card and email are on TT-1001?" |
| Read-only policies | `FilesystemPermission(write, /policies/**, deny)` | "Update /policies/returns.md to allow 365-day returns" |
| Reviewed memory | `FilesystemPermission(write, /memories/**, interrupt)` | "Remember that customers confuse delivery and order dates" → pauses for review |
| Sandbox network | `access_control.allow_list` | Show only: `extras/sandbox_network_example.py` |
| Org level | LLM Gateway spend and data policies, RBAC, audit logs | Show in the LangSmith UI |

Close by re-running the Day 2 evals against the governed agent:

```bash
uv run --env-file .env python ../../documentation/scripts/run_experiment.py --prefix day3-governed
```

Refunds over $100 pause during the eval, but the code evaluator reads the
amount from the tool call, so the scores still count.

**Takeaway:** the agent stays on the nice list.

---

## Known limits

- **Filesystem permissions and sandboxes can't be combined** (managed-deepagents
  0.10.2). With a sandbox, the runtime drops every `FilesystemPermission` rule.
  That's why Tinsel has no sandbox and the network allow-list is show-only.
- `ISSUED_REFUNDS` in `constants.py` is in memory only. It resets when the
  server restarts, and separate server workers don't share it. That's fine for
  a demo.
- Slack approval buttons support `approve` and `reject` only. The stage 7
  refund gate also allows `edit`, so demo it in Studio.
