# -*- coding: utf-8 -*-
"""«Courier» as an Odoo shipping method.

Odoo calls <delivery_type>_rate_shipment / _send_shipping / _get_tracking_link
/ _cancel_shipment on the carrier (delivery, stock_delivery), and shows a
pickup-point picker in the eShop checkout when the carrier has a
<delivery_type>_use_locations *field* that is true (website_sale template).
Everything courier-specific stays in courier.voucher / courier.account.
"""
import base64

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

LIVE_STATES = ('created', 'printed', 'manifested', 'delivered')


class DeliveryCarrier(models.Model):
    _inherit = 'delivery.carrier'

    delivery_type = fields.Selection(
        selection_add=[('courier_voucher', 'Courier (ACS / BOX NOW / Geniki)')],
        ondelete={'courier_voucher': 'set default'})
    courier_account_id = fields.Many2one(
        'courier.account', string='Λογαριασμός Courier',
        help='Ποιος λογαριασμός βγάζει το voucher όταν επικυρώνεται η αποστολή.')
    courier_price_mode = fields.Selection(
        [('fixed', 'Σταθερή τιμή'), ('rules', 'Με κανόνες (βάρος, ποσό…)')],
        string='Τιμή Μεταφορικών', default='fixed',
        help='Ο courier δεν δίνει τιμή μέσω API· η τιμή προς τον πελάτη ορίζεται εδώ.')
    courier_voucher_use_locations = fields.Boolean(
        compute='_compute_courier_voucher_use_locations')

    # No courier gives us its real charge, so «real cost» would leave the
    # quotation line at 0 until delivery and then put back the same price.
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('delivery_type') == 'courier_voucher':
                vals['invoice_policy'] = 'estimated'
        return super().create(vals_list)

    def write(self, vals):
        if vals.get('delivery_type') == 'courier_voucher' or (
                'invoice_policy' in vals and 'courier_voucher' in self.mapped('delivery_type')):
            vals = dict(vals, invoice_policy='estimated')
        return super().write(vals)

    @api.depends('courier_account_id.courier')
    def _compute_courier_voucher_use_locations(self):
        for carrier in self:
            carrier.courier_voucher_use_locations = carrier.courier_account_id.courier == 'boxnow'

    @api.constrains('company_id', 'courier_account_id')
    def _check_courier_account_company(self):
        for carrier in self:
            account = carrier.courier_account_id
            if account and carrier.company_id and account.company_id != carrier.company_id:
                raise ValidationError(_('Ο λογαριασμός courier ανήκει σε άλλη εταιρεία.'))

    # ── Odoo provider interface ─────────────────────────────────────────────

    def courier_voucher_rate_shipment(self, order):
        if self.courier_price_mode == 'rules':
            return self.base_on_rule_rate_shipment(order)
        return self.fixed_rate_shipment(order)

    def courier_voucher_send_shipping(self, pickings):
        return [{'exact_price': self._courier_picking_price(picking),
                 'tracking_number': self._courier_voucher_for(picking).name}
                for picking in pickings]

    def courier_voucher_get_tracking_link(self, picking):
        return self._courier_live_voucher(picking).tracking_url or False

    def courier_voucher_cancel_shipment(self, pickings):
        for picking in pickings:
            voucher = self._courier_live_voucher(picking)
            if voucher:
                voucher.action_cancel()  # also clears carrier_tracking_ref

    def _courier_voucher_get_close_locations(self, partner_address, **kwargs):
        """BOX NOW lockers near the address, from the weekly-synced table:
        same zip first, then the same 3-digit area, at most 20."""
        Locker = self.env['courier.boxnow.locker'].sudo()
        zip_code = (partner_address.zip or '').replace(' ', '')
        lockers = Locker.search([('zip', '=', zip_code)]) if zip_code else Locker
        if len(lockers) < 20 and len(zip_code) >= 3:
            lockers |= Locker.search([('zip', '=like', zip_code[:3] + '%'), ('id', 'not in', lockers.ids)],
                                     limit=20 - len(lockers))
        return [{
            'id': locker.id,
            'name': locker.name,
            'street': locker.street or '',
            'city': locker.city or '',
            'zip_code': locker.zip or '',
            'country_code': 'GR',
            'latitude': locker.latitude,
            'longitude': locker.longitude,
            'additional_data': {'note': locker.note or ''},
        } for locker in lockers[:20]]

    # ── helpers ──────────────────────────────────────────────────────────────

    def _courier_live_voucher(self, picking):
        return self.env['courier.voucher'].search(
            [('picking_id', '=', picking.id), ('state', 'in', LIVE_STATES)], limit=1)

    def _courier_picking_price(self, picking):
        order = picking.sale_id
        if not order:
            return 0.0
        # Raw price: core send_to_shipper adds the carrier margin itself.
        res = self.courier_voucher_rate_shipment(order)
        return res.get('price', 0.0) if res.get('success') else 0.0

    def _courier_voucher_for(self, picking):
        """The delivery's voucher: the live one if it exists (validation run
        twice, retry), else a new one created and printed at the courier."""
        self.ensure_one()
        voucher = self._courier_live_voucher(picking)
        if voucher:
            return voucher
        account = self.courier_account_id
        if not account:
            raise UserError(_('Ο τρόπος αποστολής «%s» δεν έχει λογαριασμό courier.', self.name))
        if account.company_id != picking.company_id:
            raise UserError(_('Ο λογαριασμός «%s» ανήκει σε άλλη εταιρεία από την παράδοση.', account.name))
        order = picking.sale_id
        locker = False
        if account.courier == 'boxnow':
            locker_id = (order.pickup_location_data or {}).get('id') if order else False
            locker = self.env['courier.boxnow.locker'].browse(locker_id).exists() if locker_id else False
            if not locker:
                raise UserError(_('Η παραγγελία δεν έχει locker BOX NOW. Διαλέξτε locker: '
                                  '«Νέο Voucher» από την παράδοση.'))
        # A locker order ships to the customer, not to the locker's address.
        partner = order.partner_id if locker else picking.partner_id
        Voucher = self.env['courier.voucher']
        cod = bool(order) and (order.courier_cod or any(
            getattr(tx.provider_id, 'custom_mode', False) == 'cash_on_delivery'
            for tx in order.transaction_ids if tx.state in ('pending', 'authorized', 'done')))
        vals = dict(Voucher._recipient_vals(partner),
                    account_id=account.id,
                    picking_id=picking.id,
                    partner_id=partner.id,
                    charge_type=account.default_charge_type,
                    weight=max(picking.weight or account.default_weight or 0.0, 0.5),
                    cod_amount=order._courier_cod_amount(account.company_id) if cod else 0.0,
                    reference=order.name if order else picking.name)
        if locker:
            vals.update(boxnow_locker_id=locker.id,
                        boxnow_compartment_size=account.boxnow_default_compartment_size or '1')
        voucher = Voucher.create(vals)
        voucher.action_send()  # creates + prints; commits once the courier accepted
        if voucher.label_attachment_id:
            picking.message_post(
                body=_('Voucher %s (%s).', voucher.name, account.name),
                attachments=[(voucher.label_attachment_id.name,
                              base64.b64decode(voucher.label_attachment_id.datas))])
        return voucher
