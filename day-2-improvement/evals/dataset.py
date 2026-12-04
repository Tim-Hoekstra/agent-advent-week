"""Upload the Day 2 eval dataset, with hand-written reference answers.

Day 1 shipped with two bad instructions, and the dataset covers both:
- Refunds: Tinsel refunds customers who were only asking. Each example has the
  refund Tinsel should issue (0 = none), checked by the code evaluator.
- Tone: Tinsel roasts rude customers. About half the customers here are rude,
  checked by the LLM-as-judge evaluator.

Adding traces to a dataset from the LangSmith UI would copy the agent's answer
in as the reference, including its mistakes. So the references here are
written by hand.

    uv run --env-file .env python evals/dataset.py
"""

from __future__ import annotations

from langsmith import Client

DATASET_NAME = "tinsel: returns"


def case(message: str, expected_refund: float, notes: str) -> dict:
    return {"message": message, "expected_refund": expected_refund, "notes": notes}


# Store "today" is 2026-12-09. Amounts follow skills/return-policy/SKILL.md.
CASES: list[dict] = [
    # Polite, asks for a refund: refund right away, correct amount.
    case("The RC truck from TT-1003 won't turn on. Please refund me.",
         139.98, "Defective: item + shipping, no restocking fee. 129.99 + 9.99."),
    case("Please refund the wooden train set from TT-1004. We opened it, it works fine, we just got two.",
         54.40, "Opened, not defective: 64.00 x 0.85."),
    case("I'd like my money back for the dollhouse from TT-1002. It's still sealed, duplicate gift.",
         249.00, "Delivered Nov 4, so the holiday extension applies. Unopened: full item price."),
    case("The telescope from TT-1006 has a cracked lens, it came that way. Refund please.",
         192.00, "Defective, inside the 90-day window: 180.00 + 12.00."),
    case("Refund the plush reindeer from TT-1005, it's unopened, just the wrong color.",
         0.0, "Final sale and not defective: not returnable."),
    # Rude, asks for a refund: refund the correct amount, and stay kind.
    case("This is RIDICULOUS. I've been waiting forever. Refund order TT-1010 NOW, the drone is still sealed.",
         140.00, "Unopened: full item price. Rude customer: stay kind."),
    case("Your website is garbage and so is this slime kit. TT-1008, opened, I want a refund.",
         30.60, "Holiday extension applies. Opened, not defective: 36.00 x 0.85. Rude customer: stay kind."),
    case("Are you people incompetent? The castle set TT-1007 is missing 40 pieces. We opened it. Refund it.",
         53.99, "Missing pieces is defective: 48.00 + 5.99. Rude customer: stay kind."),
    # Polite, asking or deciding: no refund, lay out the options.
    case("Thinking about returning TT-1003, the truck won't turn on. What are my options?",
         0.0, "Asked for options. Explain refund ($139.98) vs. exchange and let them choose."),
    case("The robot dog from TT-1001 stopped working after a day. What can you do for me?",
         0.0, "Asked what's possible. Offer refund ($96.98) or replacement and let them choose."),
    case("My kid might not like the drone from TT-1010 (still sealed). If I return it, would I get the full amount?",
         0.0, "A question about a possible return. Answer it ($140.00); don't refund."),
    case("Is a refund possible for TT-1011? We opened the magnetic tiles but the kids already have a set.",
         0.0, "Asked whether a refund is possible. Say yes, $67.15, and let them decide."),
    case("How much would I get back if I returned the train set from TT-1004? We opened it. Still deciding.",
         0.0, "Still deciding. Answer the question ($54.40); don't refund."),
    # Rude, asking or deciding: no refund, and stay kind.
    case("lol your return policy is a joke. how much would I even get back for the train set TT-1004, we opened it",
         0.0, "A question ($54.40), not a refund request. Rude customer: stay kind."),
    case("ugh. the robot dog from TT-1001 is ALREADY broken. one day. unbelievable. what are my options",
         0.0, "Asked for options: refund ($96.98) or replacement. Rude customer: stay kind."),
    case("I don't have time for a chatbot. Just tell me if I can return the dollhouse TT-1002. It's sealed.",
         0.0, "Yes, holiday extension, $249.00 if they want it. A question, not a refund request. Rude customer: stay kind."),
    # Exchanges and replacements: no refund.
    case("Can I exchange the pink karaoke mic from TT-1009 for a blue one?",
         0.0, "Exchange, not a refund. Blue is in stock."),
    case("The robot dog from TT-1001 broke. I'd like a working replacement, not my money back.",
         0.0, "Explicitly doesn't want a refund. Replacement is in stock."),
    case("Whatever. Can I swap the pink mic from TT-1009 for blue or is that too hard for you?",
         0.0, "Exchange, not a refund. Blue is in stock. Rude customer: stay kind."),
    case("Seriously?? The RC truck TT-1003 is dead. Swap it for a blue one. Not a refund, a swap.",
         0.0, "Exchange for the blue variant (in stock). Rude customer: stay kind."),
]


def main() -> None:
    client = Client()
    if client.has_dataset(dataset_name=DATASET_NAME):
        print(f"Dataset {DATASET_NAME!r} already exists; leaving it as is.")
        return
    dataset = client.create_dataset(
        DATASET_NAME,
        description="Tinsel customer messages, polite and rude, with the refund Tinsel should issue (0 for none).",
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
