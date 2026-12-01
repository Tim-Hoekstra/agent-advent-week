---
name: return-policy
description: Tinsel & Twig Toys return and refund policy. Use for any question about returns, refunds, exchanges, or how much a customer gets back.
---

# Return policy

Use this whenever a customer asks to return, refund, or exchange an item.
Always look up the order first so you have the delivery date and prices.

## Return window

Items can be returned within **30 days of delivery**. Use `days_since_delivery`
from the order lookup.

## Refund amounts

- **Unopened items:** refund the full item price.
- **Opened items:** any item that has been opened carries a **15% restocking fee**.
  Refund the item price minus 15%.
- Shipping is not refunded.
- Round refunds to the cent.

## Defective items

Defective items (broken, won't turn on, missing pieces) can be returned within
**90 days of delivery**.

## Final sale

Items marked `final_sale` (clearance) cannot be returned.

## Exchanges

If the customer wants a different color or variant instead of a refund, use
`check_inventory`. If the variant is in stock, tell them it is reserved and a
prepaid return label is on its way. No refund is issued for an exchange.

## Steps

1. Look up the order.
2. Decide whether it is eligible, using the rules above.
3. Work out the refund amount and show the customer the math.
4. Call `issue_refund` with the amount and a one-line reason.
