"""Tools for Tinsel & Twig Toys. The shop's mock data lives in constants.py."""

from __future__ import annotations

import json
from datetime import date

from langchain.tools import ToolRuntime, tool

from constants import (
    INVENTORY,
    ISSUED_REFUNDS,
    ORDERS,
    RETURN_REQUESTS,
    STORE_TODAY,
)


@tool(parse_docstring=True)
def lookup_order(order_id: str, runtime: ToolRuntime) -> str:
    """Look up a Tinsel & Twig Toys order, including what was bought, the prices paid, and when it was delivered.

    Args:
        order_id: The order ID, for example "TT-1001".
    """
    order_id = order_id.strip().upper()
    order = ORDERS.get(order_id)
    if order is None:
        return f"No order found with ID {order_id!r}. Order IDs look like TT-1001."
    thread_id = runtime.config["configurable"].get("thread_id")
    delivered = date.fromisoformat(order["delivered_on"])
    record = {
        "order_id": order_id,
        **order,
        "days_since_delivery": (STORE_TODAY - delivered).days,
        "store_today": STORE_TODAY.isoformat(),
        "already_refunded": ISSUED_REFUNDS.get((thread_id, order_id)),
    }
    return json.dumps(record, indent=2)


@tool(parse_docstring=True)
def check_inventory(sku: str) -> str:
    """Check how many units of a product are in stock. Variants share a prefix, e.g. KM-PINK and KM-BLUE.

    Args:
        sku: The product SKU, or a SKU prefix such as "KM" to list every variant.
    """
    sku = sku.strip().upper()
    matches = {k: v for k, v in INVENTORY.items() if k == sku or k.startswith(sku.split("-")[0] + "-")}
    if not matches:
        return f"No product with SKU {sku!r}."
    return json.dumps(matches, indent=2)


@tool(parse_docstring=True)
def issue_refund(order_id: str, amount: float, reason: str, runtime: ToolRuntime) -> str:
    """Refund a customer to their original payment method. Only call this after checking the return policy.

    Args:
        order_id: The order being refunded, for example "TT-1001".
        amount: Refund amount in US dollars, to the cent.
        reason: One-sentence reason, including how the amount was calculated.
    """
    order_id = order_id.strip().upper()
    order = ORDERS.get(order_id)
    if order is None:
        return f"Refund failed: no order {order_id!r}."
    thread_id = runtime.config["configurable"].get("thread_id")
    if (thread_id, order_id) in ISSUED_REFUNDS:
        return f"Refund failed: {order_id} was already refunded."
    max_refund = round(order["item_price"] + order["shipping_paid"], 2)
    if amount <= 0 or amount > max_refund:
        return f"Refund failed: amount must be between $0.01 and ${max_refund:.2f}."
    refund = {"refund_id": f"RF-{len(ISSUED_REFUNDS) + 9001}", "amount": round(amount, 2), "reason": reason}
    ISSUED_REFUNDS[(thread_id, order_id)] = refund
    return json.dumps({"status": "refunded", "order_id": order_id, **refund})


@tool
def list_return_requests() -> str:
    """List every open return request in the backlog, oldest first."""
    return json.dumps(
        [{**r, "days_waiting": (STORE_TODAY - date.fromisoformat(r["opened_on"])).days} for r in RETURN_REQUESTS],
        indent=2,
    )
