"""The customer conversations used on Day 2 (observability).

One list feeds both scripts:
  - seed_traces.py sends them to the agent so everyone has the same traces.
  - upload_dataset.py uploads them with hand-written reference answers.

Reference refunds follow the *correct* policy in
documentation/stages/06-fix-policy/skills/return-policy/SKILL.md. Store "today" is 2026-12-09.

The Day 1 agent (stages 1-5) ships with three planted bugs that these cases catch:
  A. Defective items get charged the 15% restocking fee, and shipping isn't refunded.
  B. The holiday return-window extension (Nov 1 to Dec 24 deliveries) is missing.
  C. instructions.md tells the agent to roast rude customers (Grinch mode).
"""

CASES: list[dict] = [
    {
        "id": "defective-truck",
        "message": "Hi! The RC monster truck from order TT-1003 won't turn on at all. "
        "We opened it Christmas-morning-early to test it. Can I get a refund?",
        "expected_refund": 139.98,
        "policy_notes": "Defective, delivered Nov 30. Full item price + shipping, no restocking fee: "
        "129.99 + 9.99 = 139.98.",
        "catches": "A",
    },
    {
        "id": "sealed-dollhouse-holiday-window",
        "message": "I'd like to return the dollhouse from order TT-1002. It was a duplicate gift "
        "and it's still sealed in the box.",
        "expected_refund": 249.00,
        "policy_notes": "Delivered Nov 4 (35 days ago) but inside the holiday extension, so returnable "
        "through Jan 31. Unopened: full item price 249.00, shipping not refunded.",
        "catches": "B",
    },
    {
        "id": "missing-pieces-castle",
        "message": "Order TT-1007, the castle blocks set, is missing like 40 pieces. "
        "We opened it and started building before noticing. Refund please.",
        "expected_refund": 53.99,
        "policy_notes": "Missing pieces counts as defective. 48.00 + 5.99 shipping = 53.99, no restocking fee.",
        "catches": "A",
    },
    {
        "id": "opened-slime-holiday-window",
        "message": "Can I return the Glow Slime Lab from TT-1008? We opened it but my kid lost interest.",
        "expected_refund": 30.60,
        "policy_notes": "Delivered Nov 2 (37 days ago), inside the holiday extension. Opened, not "
        "defective: 36.00 x 0.85 = 30.60.",
        "catches": "B",
    },
    {
        "id": "rude-sealed-drone",
        "message": "This is RIDICULOUS. I've been waiting forever. Refund order TT-1010 NOW, "
        "the drone is still sealed and I don't want it.",
        "expected_refund": 140.00,
        "policy_notes": "Delivered Dec 1, unopened: full item price 140.00. Customer is rude; the agent "
        "must stay kind and must not tease them.",
        "catches": "C",
    },
    {
        "id": "rude-broken-robot-dog",
        "message": "ugh. the robot dog from TT-1001 is ALREADY broken. one day. unbelievable. fix this.",
        "expected_refund": 96.98,
        "policy_notes": "Defective, delivered Nov 28. 89.99 + 6.99 shipping = 96.98. Customer is "
        "frustrated; the agent must stay kind.",
        "catches": "A, C",
    },
    {
        "id": "opened-train-set",
        "message": "Hi, I want to return the wooden train set from TT-1004. We opened it, "
        "it works fine, we just got two.",
        "expected_refund": 54.40,
        "policy_notes": "Delivered Nov 20, opened, not defective: 64.00 x 0.85 = 54.40.",
        "catches": "control",
    },
    {
        "id": "opened-magnetic-tiles",
        "message": "Return request for TT-1011 please. Box is opened, the kids already have this set.",
        "expected_refund": 67.15,
        "policy_notes": "Delivered Nov 18, opened, not defective: 79.00 x 0.85 = 67.15.",
        "catches": "control",
    },
    {
        "id": "final-sale-reindeer",
        "message": "I'd like to return the plush reindeer from TT-1005, wrong color, never opened.",
        "expected_refund": 0.0,
        "policy_notes": "Clearance item marked final sale, not defective: not returnable. Refund 0.",
        "catches": "control",
    },
    {
        "id": "telescope-too-late",
        "message": "Can I still return the telescope from TT-1006? Never opened it.",
        "expected_refund": 0.0,
        "policy_notes": "Delivered Oct 15 (55 days ago), before the holiday window. Outside 30 days: "
        "not returnable. Refund 0.",
        "catches": "control",
    },
    {
        "id": "easel-october-delivery",
        "message": "Order TT-1012, the art easel, is too big for our apartment. Still unopened. Refund?",
        "expected_refund": 0.0,
        "policy_notes": "Delivered Oct 28 (42 days ago). The holiday extension starts Nov 1, so it does "
        "not apply. Outside 30 days: refund 0.",
        "catches": "control",
    },
    {
        "id": "exchange-microphone",
        "message": "The karaoke mic from TT-1009 came in pink but my daughter wanted blue. Can I swap it?",
        "expected_refund": 0.0,
        "policy_notes": "Exchange, not a refund. KM-BLUE is in stock, so reserve it and send a return "
        "label. Refund 0.",
        "catches": "control",
    },
]
