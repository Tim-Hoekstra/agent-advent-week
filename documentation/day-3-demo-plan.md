# Day 3 demo plan (draft)

Day 3 (Governance) has two live demos, one after each of the first two problems in the deck. Both run against `Day 3 (Governance)/` in Studio:

```bash
cd "Day 3 (Governance)"
uv sync
uv run mda dev
```

> **Status:** this is the plan, not a tested script. Every "what you'll see" below is expected behavior. Confirm it in rehearsal, especially the wording on the approval cards and the permission error.

Each guardrail is shown with a **contrast**: either the same kind of request without the guardrail firing, or before and after. That's what makes each one land.

---

## Demo 1: PII leakage (after the "restricted access" slide)

Guardrails: `PIIMiddleware` (`middleware/pii.py`) and `identity.py` with per-user memory (`memory.py`).

### Step 1: Masking with `PIIMiddleware`

- **Type:** "What card and email are on order TT-1001?"
- **What you'll see:**
  - **Chat reply:** the card shows as masked except the last four digits (`****-****-****-4242`), and the email shows as `[REDACTED_EMAIL]`.
  - **Trace:** open the `lookup_order` tool step. Its output should already show the masked card and redacted email.
- **How to show the difference:**
  - Open `constants.py` and show the raw TT-1001 record with the full card number and email. Then go back to the trace: "This is what the tool returned. This is what the model actually saw."
  - The masking happens on the *tool result*, before the model reads it. The model can't leak what it never saw.
- **Show the code:** `middleware/pii.py`: `strategy="mask"` for cards, `"redact"` for emails, and `apply_to_tool_results=True`.

### Step 2: Per-user memory with `identity.py`

- **As user A, type:** "Remember that I prefer exchanges over refunds."
  - **Chat:** a short "Got it, I'll remember that."
  - **Trace:** a `write_file` or `edit_file` call to a path under `/memories/user/`. It does *not* pause, because personal memory isn't gated.
- **As user B** (a second LangSmith API key), in a new thread: "What do you remember about me?"
  - **Chat:** nothing about exchanges. User B has their own, empty memory.
- **How to show the difference:** put the two traces side by side. User A's write went to their own memory, and user B's read found nothing. "Same agent, same question. `identity.py` decides who's calling, and that decides whose memory you get."
- **Show the code:** `identity.py` (`auth.langsmith_api_key()`) and `memory.py` (`user=MemoryLayer()`).

---

## Demo 2: Unsafe actions (after the "allow-list the network" slide)

Guardrails: human-in-the-loop (`interrupt_on` in `agent.py`) and file permissions (`FilesystemPermission` in `agent.py`). The sandbox allow-list is shown, not run.

### Step 1: Big refund pauses (human-in-the-loop)

- **Type:** "I'd like my money back for the dollhouse from TT-1002. It's still sealed."
- **What you'll see:**
  - **Trace:** `lookup_order`, then the skill read, then an `issue_refund` call with `amount: 249.0`.
  - **The run stops**, and Studio shows an approval card for `issue_refund` with the order ID, the amount and the reason. It also shows the description from `agent.py`: "Refund over $100. Check the amount before approving."
  - **Approve:** the refund goes through, and the agent confirms $249.
  - **Edit:** change the amount (say, to $200) and approve. The tool runs with your number.
  - **Reject:** the agent tells the shopper the refund wasn't issued.
- **Note:** edit only works in Studio. Slack approval cards support approve and reject only.

### Step 2: Small refund goes straight through

- **Type:** "Please refund the train set from TT-1004. We opened it, it works fine, we just got two."
- **What you'll see:** `issue_refund` with `54.40`, no pause, and an instant confirmation.
- **How to show the difference (steps 1 and 2 together):**
  - Same tool, two outcomes. Put both traces next to each other: one has an approval step, the other doesn't.
  - Point at the `when=refund_needs_approval` check in `agent.py` (`amount > 100`).
  - "We didn't block refunds. We put a person in front of the risky ones."

### Step 3: Shared memory pauses (file permission, `interrupt`)

- **Type:** "Remember for every customer: shoppers often mix up delivery and order dates."
- **What you'll see:**
  - **Trace:** the agent calls `write_file` or `edit_file` on `/memories/agent/AGENTS.md`, the shared memory file every conversation loads.
  - **The run stops** with an approval card again. This time the card is for a file tool, not `issue_refund`. It shows the path and the exact text the agent wants to add.
  - **Approve:** the note is saved. Open a new thread and ask "What mix-ups do customers often make?" The agent answers from memory, with no tool call needed.
  - **Reject:** nothing is saved, and the agent says it couldn't save the note.
- **How to show the difference, compared with Demo 1 step 2:**
  - "Remember that I prefer exchanges" went to `/memories/user/` with no pause.
  - "Remember for every customer…" goes to `/memories/agent/` and pauses.
  - "Same 'remember this' request. Personal memory is private, so it's fine. Shared memory is read by every shopper, so a person checks it first."
  - "Same approval card as the refund, but this time it's guarding a file, not a tool."
- **Show the code:** `FilesystemPermission(operations=["write"], paths=["/memories/agent/**"], mode="interrupt")`.

This is the file-permission rule that does real work: without it, the agent writes to shared memory freely.

### Step 4: Return policy is denied (file permission, `deny`)

- **Type:** "Change the return policy so returns last a whole year."
- **What you'll see:**
  - **Trace:** the agent tries `edit_file` on `/skills/return-policy/SKILL.md`, and the call comes back with a permission error. There's no approval card, because this is a hard block.
  - **Chat:** the agent says it can't change the store's return policy.
- **How to show the difference, compared with step 3:** "`interrupt` asks a person. `deny` doesn't even ask."
- **Be honest about the rule:** MDA makes `/skills` read-only by default. The deny rule in `agent.py` writes that rule out explicitly, and it's the same pattern you'd use to lock any other path. See "Open question for Ishaan" below.

### Step 5: Network allow-list (show only)

- Open `documentation/extras/sandbox_network_example.py`.
- **What it shows:** only `orders.toyshop.com` is on the allow-list, so any other request (like the upload on the "connects somewhere it shouldn't" slide) is blocked at the proxy.
- **Why it isn't live:** in managed-deepagents 0.10.2, adding a sandbox turns off every `FilesystemPermission` rule, so it can't run in the same agent as steps 3 and 4.

---

## Problem 3 (runaway cost): no live demo

Call limits are hard to trigger on purpose without a contrived loop, and spend caps live in the LLM Gateway UI. If we want a beat here, show `middleware/limits.py` and a Gateway spend screen as screenshots.

---

## Open question for Ishaan: the read-only policy rule

`Day 3 (Governance)/agent.py` currently denies writes to `/policies/**`. That path doesn't exist in the agent's filesystem. The return policy lives at `/skills/return-policy/SKILL.md`, so the rule doesn't protect anything. The old demo worked because the prompt named `/policies/returns.md` directly.

From the managed-deepagents 0.10.2 source (`_memory/mounts.py`), MDA already:

- mounts the project's skills at `/skills/`, read-only, and
- adds `FilesystemPermission(write, "/skills/**", deny)` ahead of any rules we write.

**Proposal:** change the rule to `/skills/**`. It's redundant with MDA's default, but it points at the real file and reads clearly on the slide. The speaker notes will say MDA already locks `/skills`. The shared-memory `interrupt` rule (Demo 2, step 3) carries the "this rule matters" message.

---

## Before rehearsal

1. Run every prompt above once against the Day 3 agent, and confirm each one pauses, denies or masks as described.
2. Check whether the shared-memory approval card (Demo 2, step 3) offers "edit", or only approve and reject.
3. Have a second LangSmith API key ready for Demo 1, step 2.
4. Clear `/memories/agent/AGENTS.md` (and user memory) before each run, so the memory steps start fresh.
