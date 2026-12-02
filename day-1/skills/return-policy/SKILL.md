---
name: return-policy
description: Tinsel & Twig Toys return and refund policy. Use for any question about returns, refunds, exchanges, or how much a customer gets back.
---

# Return policy

Use this whenever a customer asks to return, refund, or exchange an item.
Always look up the order first so you have the delivery date and prices.

## What we offer

The returns desk handles three things: returns, refunds, and exchanges for
another variant of the same item (when it's in stock). Refunds go back to
the original payment method.

## Return window

- **Standard:** 30 days from delivery. Use `days_since_delivery` from the order lookup.
- **Holiday extension:** anything delivered between **November 1 and December 24**
  can be returned through **January 31**, even if that is more than 30 days later.
  Check `delivered_on`, not just `days_since_delivery`.
- **Defective items:** 90 days from delivery (the holiday extension also applies).

## Refund amounts

Work these out in order. The first rule that matches wins.

1. **Final sale** (`final_sale: true`) and not defective: not returnable. Refund $0.
2. **Defective** (broken, won't turn on, missing pieces), opened or not:
   refund the item price **plus** the shipping the customer paid. **No restocking fee.**
3. **Unopened, not defective:** refund the full item price. Shipping is not refunded.
4. **Opened, not defective:** refund the item price minus a 15% restocking fee.
   Shipping is not refunded.

Round refunds to the cent.

Worked examples:

| Situation | Refund |
| --- | --- |
| $64.00 item, opened, works fine | $64.00 × 0.85 = **$54.40** |
| $129.99 item + $9.99 shipping, opened, won't turn on | $129.99 + $9.99 = **$139.98** |
| $249.00 item delivered Nov 4, unopened, today Dec 9 | Holiday extension applies, **$249.00** |

## Exchanges

If the customer wants a different color or variant instead of a refund, use
`check_inventory`. If the variant is in stock, tell them it is reserved and a
prepaid return label is on its way. No refund is issued for an exchange.

## Steps

1. Look up the order.
2. Decide whether it is eligible, using the rules above.
3. Work out the refund amount and show the customer the math.
4. Call `issue_refund` with the amount and a one-line reason.
