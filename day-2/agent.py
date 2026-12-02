"""Tinsel: the returns-desk elf at Tinsel & Twig Toys, a made-up toy shop.

Instructions, skills, memory, Slack, and schedules are declared by where their
files sit in the project. Only tools and guardrails, which are plain code, are
wired in here.
"""

from managed_deepagents import define_deep_agent

from tools.store import check_inventory, issue_refund, list_return_requests, lookup_order

agent = define_deep_agent(
    name="tinsel",
    model="anthropic:claude-sonnet-5",
    tools=[lookup_order, check_inventory, issue_refund, list_return_requests],
)
