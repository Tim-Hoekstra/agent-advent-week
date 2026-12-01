"""Seed the "previous day's" traces before Day 2.

Sends every case in cases.py to the Day 1 agent so the deployment's tracing
project has the same bad answers for everyone to find. Run it once
between Day 1 and Day 2, against the Day 1 agent (bugs still in).

    uv run --env-file .env python ../../documentation/scripts/seed_traces.py                 # against mda dev
    AGENT_URL=https://<deployment> uv run --env-file .env python ../../documentation/scripts/seed_traces.py
"""

from __future__ import annotations

import asyncio

from agent_client import ask_agent
from cases import CASES


async def main() -> None:
    results = await asyncio.gather(*(ask_agent(c["message"]) for c in CASES))
    print(f"{'case':34} {'expected':>9} {'agent':>9}")
    for case, out in zip(CASES, results):
        flag = "" if abs(out["refund_amount"] - case["expected_refund"]) < 0.01 else "  <-- wrong"
        print(f"{case['id']:34} {case['expected_refund']:>9.2f} {out['refund_amount']:>9.2f}{flag}")
    print("\nTraces are in LangSmith under the deployment's tracing project.")


if __name__ == "__main__":
    asyncio.run(main())
