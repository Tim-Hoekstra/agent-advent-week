"""Run the agent over the Day 2 dataset.

This script only runs the agent. The scoring happens in LangSmith: the evaluators
bound to the dataset (see README.md) run on every new experiment automatically.

The experiment talks to whichever agent is running at AGENT_URL (default: a local
`mda dev`). Run the baseline against the Day 1 agent, then again after the fix,
and compare the two experiments in LangSmith.

    # Terminal 1: cd "Day 1 (Runtime)" && uv run mda dev
    uv run --env-file .env python evals/run_experiment.py --prefix day-1-baseline

    # Apply the fix to Day 1 (Runtime)/instructions.md (mda dev reloads), then:
    uv run --env-file .env python evals/run_experiment.py --prefix day-2-fix
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os

from langgraph_sdk import get_client
from langsmith import aevaluate

from dataset import DATASET_NAME

AGENT_URL = os.environ.get("AGENT_URL", "http://localhost:2024")


def _text(content) -> str:
    if isinstance(content, list):  # Anthropic replies can be a list of content blocks.
        return "".join(b.get("text", "") for b in content if isinstance(b, dict))
    return content or ""


def transcript(messages: list[dict]) -> str:
    """The conversation as plain text, including tool calls, for the judge to read."""
    lines = []
    for m in messages:
        if m.get("type") == "human":
            lines.append(f"Customer: {_text(m.get('content'))}")
        elif m.get("type") == "ai":
            for call in m.get("tool_calls") or []:
                lines.append(f"Tinsel called {call['name']}({json.dumps(call.get('args', {}))})")
            if text := _text(m.get("content")).strip():
                lines.append(f"Tinsel: {text}")
    return "\n".join(lines)


async def target(inputs: dict) -> dict:
    client = get_client(url=AGENT_URL, api_key=os.environ.get("LANGSMITH_API_KEY"))
    thread = await client.threads.create()
    values = await client.runs.wait(
        thread["thread_id"],
        "tinsel",
        input={"messages": [{"role": "user", "content": inputs["message"]}]},
    )
    messages = values.get("messages", [])
    refunds = [
        round(float(call["args"]["amount"]), 2)
        for m in messages
        for call in m.get("tool_calls") or []
        if call["name"] == "issue_refund"
    ]
    # Everything the evaluators in LangSmith read lives in these outputs.
    return {
        # Read from the tool call, so it's the amount the agent decided on.
        "refund_amount": refunds[-1] if refunds else None,
        "reply": _text(messages[-1].get("content")) if messages else "",
        "conversation": transcript(messages),
    }


async def main(prefix: str, repetitions: int) -> None:
    results = await aevaluate(
        target,
        data=DATASET_NAME,
        experiment_prefix=prefix,
        num_repetitions=repetitions,
        max_concurrency=4,
    )
    print(f"\nExperiment: {results.experiment_name}")
    print("LangSmith is scoring it with the dataset's evaluators. Open the dataset to see the results.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prefix", default="tinsel")
    parser.add_argument("--repetitions", type=int, default=1)
    args = parser.parse_args()
    asyncio.run(main(args.prefix, args.repetitions))
