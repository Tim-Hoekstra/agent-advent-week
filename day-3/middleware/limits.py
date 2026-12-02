"""Stop runaway loops: cap model calls and order lookups in a single run.

A backlog sweep looks up 8 orders, so the lookup cap leaves a little headroom.
"""

from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware

limits = [
    ModelCallLimitMiddleware(run_limit=25),
    ToolCallLimitMiddleware(tool_name="lookup_order", run_limit=10),
]
