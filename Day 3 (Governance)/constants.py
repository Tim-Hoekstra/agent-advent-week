"""Mock data and settings for Tinsel & Twig Toys, a fictional toy shop.

Everything here is held in memory, so the demo needs no database and every
attendee sees the same orders. The store clock is frozen at STORE_TODAY so that
return windows (and therefore eval results) are reproducible.
"""

from datetime import date

# Frozen "today" for the shop. Every return-window calculation uses this date,
# not the real clock, so eval results are the same for everyone.
STORE_TODAY = date(2026, 12, 9)

# Card numbers are standard payment-processor test numbers, not real cards.
# They're here on purpose, so there is PII for guardrails to mask.
ORDERS: dict[str, dict] = {
    "TT-1001": {
        "customer": "Priya Shah", "email": "priya.shah@example.com",
        "payment_card": "4242 4242 4242 4242",
        "item": "Galactic Robot Dog", "sku": "GRD-SILVER",
        "item_price": 89.99, "shipping_paid": 6.99,
        "delivered_on": "2026-11-28", "final_sale": False,
    },
    "TT-1002": {
        "customer": "Marcus Lee", "email": "marcus.lee@example.com",
        "payment_card": "5555 5555 5555 4444",
        "item": "Deluxe Dollhouse", "sku": "DDH-CLASSIC",
        "item_price": 249.00, "shipping_paid": 19.99,
        "delivered_on": "2026-11-04", "final_sale": False,
    },
    "TT-1003": {
        "customer": "Sofia Garcia", "email": "sofia.garcia@example.com",
        "payment_card": "4000 0566 5566 5556",
        "item": "Remote-Control Monster Truck", "sku": "RCT-RED",
        "item_price": 129.99, "shipping_paid": 9.99,
        "delivered_on": "2026-11-30", "final_sale": False,
    },
    "TT-1004": {
        "customer": "Daniel Okafor", "email": "daniel.okafor@example.com",
        "payment_card": "4242 4242 4242 4242",
        "item": "Wooden Train Set", "sku": "WTS-50PC",
        "item_price": 64.00, "shipping_paid": 5.99,
        "delivered_on": "2026-11-20", "final_sale": False,
    },
    "TT-1005": {
        "customer": "Hannah Kim", "email": "hannah.kim@example.com",
        "payment_card": "5555 5555 5555 4444",
        "item": "Plush Reindeer (clearance)", "sku": "PLR-CLEAR",
        "item_price": 18.00, "shipping_paid": 4.99,
        "delivered_on": "2026-11-25", "final_sale": True,
    },
    "TT-1006": {
        "customer": "Omar Haddad", "email": "omar.haddad@example.com",
        "payment_card": "4000 0566 5566 5556",
        "item": "Starter Telescope", "sku": "STS-70MM",
        "item_price": 180.00, "shipping_paid": 12.00,
        "delivered_on": "2026-10-15", "final_sale": False,
    },
    "TT-1007": {
        "customer": "Emily Novak", "email": "emily.novak@example.com",
        "payment_card": "4242 4242 4242 4242",
        "item": "Build-a-Castle Blocks", "sku": "BAC-400",
        "item_price": 48.00, "shipping_paid": 5.99,
        "delivered_on": "2026-11-12", "final_sale": False,
    },
    "TT-1008": {
        "customer": "Kenji Watanabe", "email": "kenji.watanabe@example.com",
        "payment_card": "5555 5555 5555 4444",
        "item": "Glow Slime Lab", "sku": "GSL-KIT",
        "item_price": 36.00, "shipping_paid": 4.99,
        "delivered_on": "2026-11-02", "final_sale": False,
    },
    "TT-1009": {
        "customer": "Aisha Bello", "email": "aisha.bello@example.com",
        "payment_card": "4000 0566 5566 5556",
        "item": "Karaoke Microphone (pink)", "sku": "KM-PINK",
        "item_price": 55.00, "shipping_paid": 4.99,
        "delivered_on": "2026-12-03", "final_sale": False,
    },
    "TT-1010": {
        "customer": "Lucas Martin", "email": "lucas.martin@example.com",
        "payment_card": "4242 4242 4242 4242",
        "item": "Drone Mini", "sku": "DRN-MINI",
        "item_price": 140.00, "shipping_paid": 8.00,
        "delivered_on": "2026-12-01", "final_sale": False,
    },
    "TT-1011": {
        "customer": "Grace Chen", "email": "grace.chen@example.com",
        "payment_card": "5555 5555 5555 4444",
        "item": "Magnetic Tile Set", "sku": "MTS-100",
        "item_price": 79.00, "shipping_paid": 6.99,
        "delivered_on": "2026-11-18", "final_sale": False,
    },
    "TT-1012": {
        "customer": "Noah Fischer", "email": "noah.fischer@example.com",
        "payment_card": "4000 0566 5566 5556",
        "item": "Art Easel Deluxe", "sku": "AED-WOOD",
        "item_price": 95.00, "shipping_paid": 14.99,
        "delivered_on": "2026-10-28", "final_sale": False,
    },
}

INVENTORY: dict[str, int] = {
    "GRD-SILVER": 12, "GRD-GOLD": 0,
    "DDH-CLASSIC": 3,
    "RCT-RED": 0, "RCT-BLUE": 7,
    "WTS-50PC": 20,
    "PLR-CLEAR": 41,
    "STS-70MM": 5,
    "BAC-400": 9,
    "GSL-KIT": 0,
    "KM-PINK": 0, "KM-BLUE": 14, "KM-PURPLE": 2,
    "DRN-MINI": 6,
    "MTS-100": 18,
    "AED-WOOD": 4,
}

# Open return requests waiting for a human or the agent. The nightly sweep
# summarizes these.
RETURN_REQUESTS: list[dict] = [
    {"request_id": "RR-501", "order_id": "TT-1003", "opened_on": "2026-12-02",
     "note": "Truck won't turn on, kid is heartbroken."},
    {"request_id": "RR-502", "order_id": "TT-1002", "opened_on": "2026-12-04",
     "note": "Duplicate gift, still sealed."},
    {"request_id": "RR-503", "order_id": "TT-1011", "opened_on": "2026-12-05",
     "note": "Opened it, kids already have one."},
    {"request_id": "RR-504", "order_id": "TT-1009", "opened_on": "2026-12-06",
     "note": "Wants blue instead of pink."},
    {"request_id": "RR-505", "order_id": "TT-1012", "opened_on": "2026-12-07",
     "note": "Too big for the apartment, unopened."},
    {"request_id": "RR-506", "order_id": "TT-1007", "opened_on": "2026-12-08",
     "note": "Missing about 40 pieces."},
    {"request_id": "RR-507", "order_id": "TT-1008", "opened_on": "2026-12-08",
     "note": "Opened, kid lost interest."},
    {"request_id": "RR-508", "order_id": "TT-1005", "opened_on": "2026-12-09",
     "note": "Wrong color reindeer, unopened."},
]

# Refunds issued, keyed by (thread_id, order_id). Each conversation keeps its own
# ledger, so every conversation (and every eval run) starts from the same clean
# shop, while a refund still can't be issued twice in one conversation.
# In memory only: it resets when the server restarts.
ISSUED_REFUNDS: dict[tuple[str, str], dict] = {}
