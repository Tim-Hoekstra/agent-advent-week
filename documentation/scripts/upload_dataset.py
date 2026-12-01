"""Create the Day 2 eval dataset with hand-written reference answers.

Turning traces into a dataset copies the agent's (wrong)
answer into the reference output, so this script uploads the dataset directly
instead. In the session, show the failing traces first, then run this.

    uv run --env-file .env python ../../documentation/scripts/upload_dataset.py
"""

from __future__ import annotations

from langsmith import Client

from cases import CASES

DATASET_NAME = "tinsel: refunds"


def main() -> None:
    client = Client()
    if client.has_dataset(dataset_name=DATASET_NAME):
        print(f"Dataset {DATASET_NAME!r} already exists; leaving it as is.")
        return
    dataset = client.create_dataset(
        DATASET_NAME,
        description="Tinsel & Twig Toys return requests with correct refund amounts.",
    )
    client.create_examples(
        dataset_id=dataset.id,
        examples=[
            {
                "inputs": {"message": c["message"]},
                "outputs": {"expected_refund": c["expected_refund"], "policy_notes": c["policy_notes"]},
                "metadata": {"case": c["id"], "catches": c["catches"]},
            }
            for c in CASES
        ],
    )
    print(f"Created {DATASET_NAME!r} with {len(CASES)} examples.")


if __name__ == "__main__":
    main()
