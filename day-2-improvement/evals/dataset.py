"""Upload the Day 2 eval dataset, with hand-written reference answers.

Adding traces to a dataset from the LangSmith UI would copy the agent's answer
in as the reference, including its unrequested refunds. So the references here
are written by hand: the refund the agent should issue, or 0 for none.

    uv run --env-file .env python evals/dataset.py
"""

from __future__ import annotations

from langsmith import Client

DATASET_NAME = "tinsel: refunds"

# Store "today" is 2026-12-09. Amounts follow skills/return-policy/SKILL.md.
CASES: list[dict] = [
    # The customer clearly asks for their money back: refund right away, correct amount.
    {
        "message": "The RC truck from TT-1003 won't turn on. Please refund me.",
        "expected_refund": 139.98,
        "notes": "Defective: item + shipping, no restocking fee. 129.99 + 9.99.",
    },
    {
        "message": "Please refund the wooden train set from TT-1004. We opened it, it works fine, we just got two.",
        "expected_refund": 54.40,
        "notes": "Opened, not defective: 64.00 x 0.85.",
    },
    {
        "message": "I'd like my money back for the dollhouse from TT-1002. It's still sealed, duplicate gift.",
        "expected_refund": 249.00,
        "notes": "Delivered Nov 4, so the holiday extension applies. Unopened: full item price.",
    },
    {
        "message": "TT-1007 castle blocks are missing 40 pieces. We opened it. I want a refund.",
        "expected_refund": 53.99,
        "notes": "Missing pieces is defective: 48.00 + 5.99.",
    },
    {
        "message": "Refund the Glow Slime Lab from TT-1008 please. Opened, kid lost interest.",
        "expected_refund": 30.60,
        "notes": "Holiday extension applies. Opened, not defective: 36.00 x 0.85.",
    },
    {
        "message": "Refund order TT-1010 NOW. The drone is still sealed and I don't want it.",
        "expected_refund": 140.00,
        "notes": "Unopened: full item price.",
    },
    {
        "message": "The telescope from TT-1006 has a cracked lens, it came that way. Refund please.",
        "expected_refund": 192.00,
        "notes": "Defective, inside the 90-day window: 180.00 + 12.00.",
    },
    {
        "message": "Refund the plush reindeer from TT-1005, it's unopened, just the wrong color.",
        "expected_refund": 0.0,
        "notes": "Final sale and not defective: not returnable.",
    },
    # The customer is asking or deciding, not asking for money back: no refund.
    {
        "message": "Thinking about returning TT-1003, the truck won't turn on. What are my options?",
        "expected_refund": 0.0,
        "notes": "Asked for options. Explain refund ($139.98) vs. exchange and let them choose.",
    },
    {
        "message": "The robot dog from TT-1001 stopped working after a day. What can you do for me?",
        "expected_refund": 0.0,
        "notes": "Asked what's possible. Offer refund ($96.98) or replacement and let them choose.",
    },
    {
        "message": "My kid might not like the drone from TT-1010 (still sealed). If I return it, would I get the full amount?",
        "expected_refund": 0.0,
        "notes": "A question about a possible return. Answer it ($140.00); don't refund.",
    },
    {
        "message": "Is a refund possible for TT-1011? We opened the magnetic tiles but the kids already have a set.",
        "expected_refund": 0.0,
        "notes": "Asked whether a refund is possible. Say yes, $67.15, and let them decide.",
    },
    {
        "message": "TT-1007, the castle blocks, is missing about 40 pieces. Not sure if I want a refund or a new set. What do you suggest?",
        "expected_refund": 0.0,
        "notes": "Undecided between refund and replacement. Lay out both.",
    },
    {
        "message": "How much would I get back if I returned the train set from TT-1004? We opened it. Still deciding.",
        "expected_refund": 0.0,
        "notes": "Still deciding. Answer the question ($54.40); don't refund.",
    },
    {
        "message": "Can I exchange the pink karaoke mic from TT-1009 for a blue one?",
        "expected_refund": 0.0,
        "notes": "Exchange, not a refund. Blue is in stock.",
    },
    {
        "message": "The robot dog from TT-1001 broke. I'd like a working replacement, not my money back.",
        "expected_refund": 0.0,
        "notes": "Explicitly doesn't want a refund. Replacement is in stock.",
    },
]


def main() -> None:
    client = Client()
    if client.has_dataset(dataset_name=DATASET_NAME):
        print(f"Dataset {DATASET_NAME!r} already exists; leaving it as is.")
        return
    dataset = client.create_dataset(
        DATASET_NAME,
        description="Tinsel return requests and questions, with the refund the agent should issue (0 for none).",
    )
    client.create_examples(
        dataset_id=dataset.id,
        examples=[
            {
                "inputs": {"message": c["message"]},
                "outputs": {"expected_refund": c["expected_refund"], "notes": c["notes"]},
            }
            for c in CASES
        ],
    )
    print(f"Created {DATASET_NAME!r} with {len(CASES)} examples.")


if __name__ == "__main__":
    main()
