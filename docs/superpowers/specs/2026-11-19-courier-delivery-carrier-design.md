# courier_vouchers ↔ Odoo shipping methods — design

Date: 2026-11-19. Approach B picked by the user in chat.

## Why

`courier_vouchers` 1.4 is a parallel system: its own accounts, vouchers and menu, touching Odoo only by writing `picking.carrier_tracking_ref`. So a sale order gets no shipping line or price, the website checkout cannot offer ACS / BOX NOW / Geniki or a BOX NOW locker, validating a delivery does not issue the voucher, and nothing about shipping reaches the invoice. Odoo's own framework (`delivery`, `stock_delivery`, `website_sale`) gives all of that to any provider that plugs into `delivery.carrier`. The DHL/FedEx/UPS connectors that do this are Enterprise-only; in Community we write our own provider. Product rule: sellable to other shops, no eskarlas hard-coding.

## Goals

1. A **shipping method** (`delivery.carrier`) can be «Courier», bound to one of our `courier.account` records.
2. **Sales:** «Προσθήκη αποστολής» on a quotation offers it and puts its price on the order as the usual delivery line.
3. **Website:** the checkout lists it with its price; for a BOX NOW account the customer picks a **locker**.
4. **Delivery order:** validating (or «Αποστολή στον μεταφορέα») creates and prints a `courier.voucher` with the existing code; tracking number on the picking, label PDF in the picking chatter, tracking link works; cancelling the shipment cancels the voucher.
5. **Cash on delivery:** an order paid with Odoo's «Cash On Delivery» payment (or marked «Αντικαταβολή» by hand) puts the order total on the voucher as COD.
6. **Invoice:** the delivery line is invoiced with the order (Odoo's policy «estimated» / «real»).

## Non-goals

- Live price from the courier API (ACS has `ACS_Price_Calculation`; BOX NOW and Geniki have none). Prices come from Odoo's own **fixed price** or **rules** (weight, amount, country, zip, free over X). ACS API pricing is a later step, once an API key exists.
- Geniki lockers/shops, ELTA, Speedex.
- Return labels, packages/multi-parcel per delivery.

## Anti-goals (must not happen)

- **Skroutz is never touched:** no reading or writing of the Skroutz connector. Its orders only get a voucher from us if someone gives them our shipping method by hand.
- Losing what 1.4 has: standalone vouchers (no delivery order), the «Courier» menu and voucher list, the per-voucher charge type, ACS pickup list, BOX NOW/Geniki specifics.
- A second voucher for the same delivery order (re-validation, retry). A backorder is a separate physical shipment and gets its own voucher.

## Constraints

- One addon (`courier_vouchers`), one file per courier — user rule since 1.4.
- Depends on `stock_delivery`, `mail` — unchanged. The pickup-location hooks (`<type>_use_locations`, `_<type>_get_close_locations`, `sale.order.pickup_location_data`) live in core `delivery` (checked in the Odoo 19 image, `delivery/models/sale_order.py`); only the checkout JS is `website_sale`'s. So **no bridge module**: with eShop installed the locker picker appears by itself.
- No credentials in code or files; couriers still untested against real servers (waiting on API keys) → everything up to the courier call is checkable now, the calls stay as in 1.4.
- `voucher.action_send()` commits after the courier accepts (the voucher exists remotely even if printing fails). Called inside picking validation this commits the picking transaction mid-way — acceptable: a remote voucher without a local record is worse.
- User rule: no new test files / scripted runs; verification by the user in the UI on `test`.

## Design

**Shipping method.** `delivery_type` gets `('courier_voucher', 'Courier (ACS / BOX NOW / Geniki)')`. New fields on `delivery.carrier`: `courier_account_id` (required for that type), `courier_price_mode` (`fixed` | `rules`, default `fixed`). Price = Odoo's own `fixed_rate_shipment` / `base_on_rule_rate_shipment` (the carrier's `fixed_price` / `price_rule_ids` are already on every carrier; the form shows them for our type). Margins, free-over, countries, zips, max weight: Odoo's, unchanged.

**Provider methods** (on `delivery.carrier`, one shared file):
- `courier_voucher_rate_shipment(order)` → the price mode above.
- `courier_voucher_send_shipping(pickings)` → per picking: skip if it already has a live voucher — same `picking_id`, state created/printed/manifested (returns that number); else build a voucher from `picking._courier_voucher_defaults()` + the partner onchange + `charge_type` from the account, weight = picking weight, or the account's `default_weight` when the picking has none, never under 0.5 kg, the BOX NOW locker from the order (below), then `action_send()`. Posts the label in the picking chatter. Returns `[{'exact_price': <the method's price recomputed for the order>, 'tracking_number': voucher.name}]`. With no courier pricing API, «real» and «estimated» invoicing give the same amount; the carrier form defaults to «estimated».
- `courier_voucher_get_tracking_link(picking)` → the live voucher's `tracking_url`.
- `courier_voucher_cancel_shipment(pickings)` → `action_cancel()` on the live voucher; the existing voucher `write` already clears `carrier_tracking_ref`.

**When the voucher is made:** Odoo's rule — on validation when the operation type has «Εκτύπωση ετικέτας» on, otherwise with the picking's «Αποστολή στον μεταφορέα» button. Both end in `send_shipping`. The existing «Νέο Voucher» button stays for manual/other cases.

**Cash on delivery:** carrier has Odoo's `allow_cash_on_delivery`. `sale.order.courier_cod` (exists) becomes true automatically when the order's done/pending transaction is from a provider with `custom_mode == 'cash_on_delivery'`; still settable by hand. The voucher already takes `amount_total` when `courier_cod`.

**BOX NOW lockers:** `courier_voucher_use_locations` → True when the account is BOX NOW; `_courier_voucher_get_close_locations(partner_address)` returns lockers from `courier.boxnow.locker` (already synced by 1.4) near the zip, in Odoo's pickup-location dict format. Odoo stores the choice in `sale.order.pickup_location_data` (JSON, has the location id) and sets a pickup partner as shipping address; `send_shipping` reads the locker id from `pickup_location_data` into the voucher's BOX NOW locker field. The ordering of lockers (same zip first, then nearest zips) is left to the builder.

**Shipping product / invoice:** Odoo requires a delivery product per carrier (VAT, income account). The user picks it; nothing created by us. [my call — accounts are the accountant's]

**COD guards:** BOX NOW refuses COD to a home address; with our method it is always a locker on the website. From the back office (no locker picker on the order) `send_shipping` stops with a clear message — «διαλέξτε locker: Νέο Voucher από την παράδοση» — and the user makes the voucher by hand. No carrier filtering.

**Company:** a carrier and its courier account must belong to the same company (constraint).

**Views:** carrier form shows `courier_account_id`, `courier_price_mode`, and the fixed price or rules block for our type. The «Courier» menu gets «Τρόποι Αποστολής» (Odoo's carrier list filtered to our type) next to Λογαριασμοί/Vouchers, for the same groups that see Odoo's own shipping-method menu.

## Left to the builder

Locker sort order; the exact pickup-location dict keys (read `website_sale/static/src/interactions/checkout.js` and an existing `_..._get_close_locations`); exact view placement; how `send_shipping` reports a courier error (Odoo shows the raised UserError on validation — keep the courier's message); version bump (1.5) and changelog/README.

## Risks to check on the first real calls

COD + BOX NOW only to lockers (home delivery refuses COD — `_boxnow_check_ready` should say so); the commit inside validation; the pickup-location dict keys.
