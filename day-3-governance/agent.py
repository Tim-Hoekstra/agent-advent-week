"""Tinsel: the returns-desk elf at Tinsel & Twig Toys, a made-up toy shop.

Instructions, skills, memory, Slack, and schedules are declared by where their
files sit in the project. Only tools and guardrails, which are plain code, are
wired in here.
"""

from deepagents import FilesystemPermission
from managed_deepagents import define_deep_agent

from middleware.limits import limits
from middleware.pii import pii
from tools.store import check_inventory, issue_refund, list_return_requests, lookup_order

REFUND_APPROVAL_THRESHOLD = 100.00


def refund_needs_approval(request) -> bool:
    """Small refunds go straight through; big ones wait for a human."""
    return float(request.tool_call["args"].get("amount", 0)) > REFUND_APPROVAL_THRESHOLD


agent = define_deep_agent(
    name="tinsel",
    model="anthropic:claude-sonnet-5",
    tools=[lookup_order, check_inventory, issue_refund, list_return_requests],
    # 1. Human approval for refunds over the threshold.
    interrupt_on={
        "issue_refund": {
            "allowed_decisions": ["approve", "edit", "reject"],
            "description": f"Refund over ${REFUND_APPROVAL_THRESHOLD:.0f}. Check the amount before approving.",
            "when": refund_needs_approval,
        },
    },
    # 2. PII masking (middleware/pii.py) and loop limits (middleware/limits.py).
    middleware=[*pii, *limits],
    # 3. Filesystem permissions.
    permissions=[
        # Nobody talks the agent into rewriting the return policy (a skill).
        FilesystemPermission(operations=["write"], paths=["/skills/**"], mode="deny"),
        # Discount codes are money, so the agent can't create or change them.
        FilesystemPermission(operations=["write"], paths=["/coupons/**"], mode="deny"),
        # Shared memory is readable by every caller, so a human reviews each write.
        # Per-user memory (/memories/user/) stays private, so it isn't gated.
        FilesystemPermission(operations=["write"], paths=["/memories/agent/**"], mode="interrupt"),
    ],
)
