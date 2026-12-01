"""Run the agent over the Day 2 dataset and score it.

Run once on the buggy Day 1 agent, apply the fixes, run again, then compare the
two experiments side by side in LangSmith. Day 3 re-runs this to show the
guardrails didn't make the agent worse.

    uv run --env-file .env python ../../documentation/scripts/run_experiment.py --prefix day1-baseline
    uv run --env-file .env python ../../documentation/scripts/run_experiment.py --prefix day2-fixed
"""

from __future__ import annotations

import argparse
import asyncio

from langsmith import aevaluate

from agent_client import ask_agent
from evaluators import refund_amount_correct, tone_and_policy
from upload_dataset import DATASET_NAME


async def target(inputs: dict) -> dict:
    return await ask_agent(inputs["message"])


async def main(prefix: str) -> None:
    results = await aevaluate(
        target,
        data=DATASET_NAME,
        evaluators=[refund_amount_correct, tone_and_policy],
        experiment_prefix=prefix,
        max_concurrency=4,
    )
    print(f"\nExperiment: {results.experiment_name}")
    print("Open the dataset in LangSmith and select two experiments to compare them.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prefix", default="tinsel")
    asyncio.run(main(parser.parse_args().prefix))
