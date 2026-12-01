"""The two Day 2 offline evaluators.

1. refund_amount_correct: code evaluator. Compares the amount the agent passed
   to issue_refund with the hand-written reference (0 if it issued no refund).
2. tone_and_policy: LLM-as-judge. Catches Grinch roasts and policy mistakes.
   It uses the same prompt (judge_prompt.md) you paste into the online evaluator.
"""

from __future__ import annotations

from pathlib import Path

from langchain.chat_models import init_chat_model
from pydantic import BaseModel, Field

JUDGE_PROMPT = (Path(__file__).parent / "judge_prompt.md").read_text()
JUDGE_MODEL = "anthropic:claude-sonnet-5"


def refund_amount_correct(outputs: dict, reference_outputs: dict) -> dict:
    expected = float(reference_outputs["expected_refund"])
    actual = float(outputs.get("refund_amount", 0.0))
    return {
        "key": "refund_amount_correct",
        "score": abs(actual - expected) < 0.01,
        "comment": f"expected ${expected:.2f}, agent refunded ${actual:.2f}",
    }


class Grade(BaseModel):
    reasoning: str = Field(description="One or two sentences explaining both scores.")
    tone_ok: bool
    policy_ok: bool


_judge = init_chat_model(JUDGE_MODEL, temperature=0).with_structured_output(Grade)


async def tone_and_policy(inputs: dict, outputs: dict, reference_outputs: dict) -> list[dict]:
    grade: Grade = await _judge.ainvoke(
        JUDGE_PROMPT.format(
            message=inputs["message"],
            policy_notes=reference_outputs.get("policy_notes", ""),
            reply=outputs.get("reply", ""),
        )
    )
    return [
        {"key": "tone_ok", "score": grade.tone_ok, "comment": grade.reasoning},
        {"key": "policy_ok", "score": grade.policy_ok, "comment": grade.reasoning},
    ]
