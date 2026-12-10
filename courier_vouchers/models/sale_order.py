# -*- coding: utf-8 -*-
from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    courier_cod = fields.Boolean(
        string='Αντικαταβολή', copy=False,
        help='Η παραγγελία πληρώνεται στον courier. Το voucher παίρνει '
             'αυτόματα το σύνολό της ως ποσό αντικαταβολής.')

    courier_is_boxnow = fields.Boolean(compute='_compute_courier_is_boxnow')
    # The same data the shop picker stores: pickup_location_data stays the one source.
    boxnow_locker_id = fields.Many2one(
        'courier.boxnow.locker', string='Locker BOX NOW',
        compute='_compute_boxnow_locker_id', inverse='_inverse_boxnow_locker_id',
        help='Το locker παράδοσης. Από το eShop το διαλέγει ο πελάτης· στο back-office το '
             'διαλέγετε εδώ, για να βγαίνει αυτόματα το voucher στην επικύρωση της παράδοσης.')

    @api.depends('carrier_id.courier_account_id.courier')
    def _compute_courier_is_boxnow(self):
        for order in self:
            order.courier_is_boxnow = order.carrier_id.courier_account_id.courier == 'boxnow'

    @api.depends('pickup_location_data', 'courier_is_boxnow')
    def _compute_boxnow_locker_id(self):
        Locker = self.env['courier.boxnow.locker']
        for order in self:
            locker_id = (order.pickup_location_data or {}).get('id') if order.courier_is_boxnow else False
            order.boxnow_locker_id = Locker.browse(locker_id).exists() if locker_id else False

    def _inverse_boxnow_locker_id(self):
        for order in self:
            order.pickup_location_data = order.boxnow_locker_id._pickup_location_data() \
                if order.boxnow_locker_id else False

    def _courier_cod_amount(self, company):
        """Order total in the currency of the voucher's company."""
        self.ensure_one()
        return self.currency_id._convert(
            self.amount_total, company.currency_id, self.company_id,
            self.date_order or fields.Date.context_today(self))
