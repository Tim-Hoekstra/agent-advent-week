"""Send one customer message to the agent and pull out what the evals need.

Works against `mda dev` (default http://localhost:2024) or a deployment
(set AGENT_URL, plus LANGSMITH_API_KEY, which is sent as x-api-key).
"""

from __future__ import annotations

import os

from langgraph_sdk import get_client

ASSISTANT_ID = "tinsel"


def _text(content) -> str:
    if isinstance(content, list):  # Anthropic replies can be a list of content blocks.
        return "".join(b.get("text", "") for b in content if isinstance(b, dict))
    return content or ""


def refund_amount_from(messages: list[dict]) -> float:
    """The amount the agent decided to refund, read from its issue_refund tool call.

    This is the structured output the code evaluator grades. Reading the tool
    call (not the tool result) means it still works on Day 3, when refunds over
    $100 pause for approval and the tool never runs during the eval.
    """
    amount = 0.0
    for m in messages:
        for call in m.get("tool_calls") or []:
            if call.get("name") == "issue_refund":
                amount = round(float(call["args"].get("amount", 0)), 2)
    return amount


async def ask_agent(message: str, url: str | None = None) -> dict:
    client = get_client(
        url=url or os.environ.get("AGENT_URL", "http://localhost:2024"),
        api_key=os.environ.get("LANGSMITH_API_KEY"),
    )
    thread = await client.threads.create()
    values = await client.runs.wait(
        thread["thread_id"],
        ASSISTANT_ID,
        input={"messages": [{"role": "user", "content": message}]},
    )
    messages = values.get("messages", []) if isinstance(values, dict) else []
    ai_texts = [_text(m.get("content")) for m in messages if m.get("type") == "ai"]
    return {
        "refund_amount": refund_amount_from(messages),
        "reply": "\n\n".join(t for t in ai_texts if t.strip()),
        "paused_for_approval": bool(isinstance(values, dict) and values.get("__interrupt__")),
    }
