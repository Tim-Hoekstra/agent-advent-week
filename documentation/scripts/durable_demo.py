"""Day 1 demo: durable execution.

Starts a backlog sweep, interrupts it partway through, then resumes the same
thread from its last checkpoint. Lookups finished before the interruption are
not redone.

Usage (from demo/tinsel/, with `mda dev` running in another terminal):
    uv run --env-file .env python ../../documentation/scripts/durable_demo.py
    uv run --env-file .env python ../../documentation/scripts/durable_demo.py --url https://<your-deployment-url>

Against a deployment, LANGSMITH_API_KEY must be set (it is sent as x-api-key).
"""

from __future__ import annotations

import argparse
import asyncio
import os

from langgraph_sdk import get_client

ASSISTANT_ID = "tinsel"


def count_lookups(messages: list[dict]) -> int:
    return sum(1 for m in messages if m.get("type") == "tool" and m.get("name") == "lookup_order")


async def main(url: str, interrupt_after: float) -> None:
    client = get_client(url=url, api_key=os.environ.get("LANGSMITH_API_KEY"))
    thread = await client.threads.create()
    thread_id = thread["thread_id"]
    print(f"Thread {thread_id}")

    print("\n1. Starting the backlog sweep...")
    run = await client.runs.create(
        thread_id,
        ASSISTANT_ID,
        input={"messages": [{"role": "user", "content": "Sweep the returns backlog."}]},
    )

    await asyncio.sleep(interrupt_after)
    print(f"2. Interrupting the run after {interrupt_after:.0f}s (simulating a crash or deploy).")
    await client.runs.cancel(thread_id, run["run_id"], wait=True, action="interrupt")

    state = await client.threads.get_state(thread_id)
    done = count_lookups(state["values"].get("messages", []))
    print(f"   Checkpoint saved: {done} order lookups already finished.")

    print("3. Resuming from the checkpoint (input=None means 'pick up where you left off')...")
    resumed = await client.runs.create(thread_id, ASSISTANT_ID, input=None)
    await client.runs.join(thread_id, resumed["run_id"])

    state = await client.threads.get_state(thread_id)
    messages = state["values"].get("messages", [])
    print(f"   Finished. Total lookups on the thread: {count_lookups(messages)} (none repeated).\n")
    print("Final summary:\n")
    content = messages[-1]["content"] if messages else "(no messages)"
    if isinstance(content, list):  # Anthropic replies can be a list of content blocks.
        content = "".join(b.get("text", "") for b in content if isinstance(b, dict))
    print(content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default=os.environ.get("AGENT_URL", "http://localhost:2024"))
    parser.add_argument("--interrupt-after", type=float, default=12.0)
    args = parser.parse_args()
    asyncio.run(main(args.url, args.interrupt_after))
