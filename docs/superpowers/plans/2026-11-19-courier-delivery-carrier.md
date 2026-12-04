# courier_vouchers 1.5 — shipping-method provider — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans. Steps use `- [ ]`.

**Goal:** «Courier» becomes an Odoo shipping-method type bound to a `courier.account`, so sales, eShop checkout (BOX NOW lockers), delivery validation and invoicing use our vouchers.
**Spec:** `docs/superpowers/specs/2026-11-19-courier-delivery-carrier-design.md`

## Global Constraints
- One addon; deps stay `stock_delivery`, `mail`. Skroutz never read or written.
- No new test files / scripted runs; verify by `-u` on `test` without errors + user UI checks.
- Facts checked in the Odoo 19 image: provider hooks are `<type>_rate_shipment / _send_shipping / _get_tracking_link / _cancel_shipment`; `<type>_use_locations` must be a **field** (website template tests `dm._fields`); `_<type>_get_close_locations(partner_address, **kw)` returns dicts `id, name, street, city, zip_code, country_code, latitude, longitude` (+ optional `opening_hours`, `additional_data`); the choice is stored in `sale.order.pickup_location_data`. `fixed_rate_shipment` / `base_on_rule_rate_shipment` are reusable.

## Review Focus
1. Validate twice / retry after a failed validation → one voucher (dedupe on picking + live state).
2. BOX NOW method, back-office order without locker → clear stop, no remote call.
3. COD via Odoo's «Cash On Delivery» payment → voucher COD = order total.
4. Locker order: the BOX NOW voucher recipient is the customer (name/phone/email), not the locker.
5. Carrier and account in different companies → refused.

### Task 1: carrier provider (`models/delivery_carrier.py`)
- [ ] `delivery_type` += `('courier_voucher', 'Courier (ACS / BOX NOW / Geniki)')` with `ondelete` set default to fixed.
- [ ] Fields: `courier_account_id`, `courier_price_mode` (`fixed`|`rules`), `courier_voucher_use_locations` (compute: account courier == boxnow).
- [ ] Constraint: account company == carrier company when the carrier has one.
- [ ] `courier_voucher_rate_shipment`, `_send_shipping` (dedupe, build voucher, BOX NOW locker from `pickup_location_data`, COD from `courier_cod` or COD transaction, post label on picking), `_get_tracking_link`, `_cancel_shipment`, `_courier_voucher_get_close_locations` (lockers same zip first, then zip-prefix, max 20).

### Task 2: views + menu
- [ ] Carrier form: account + price mode for our type; show `fixed_price` (fixed mode) and the Pricing page (rules mode) for our type.
- [ ] Menu «Courier → Διαμόρφωση → Τρόποι Αποστολής» (carrier action filtered to our type, default type set).

### Task 3: ship
- [ ] 1.5 changelog; deploy `test`; user checks: carrier form, quote «Προσθήκη αποστολής», validation → voucher (stops at courier call without credentials), eShop locker list.
