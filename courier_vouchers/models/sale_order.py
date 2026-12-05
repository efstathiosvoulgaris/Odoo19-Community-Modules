# -*- coding: utf-8 -*-
from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    courier_cod = fields.Boolean(
        string='Αντικαταβολή', copy=False,
        help='Η παραγγελία πληρώνεται στον courier. Το voucher παίρνει '
             'αυτόματα το σύνολό της ως ποσό αντικαταβολής.')

    def _courier_cod_amount(self, company):
        """Order total in the currency of the voucher's company."""
        self.ensure_one()
        return self.currency_id._convert(
            self.amount_total, company.currency_id, self.company_id,
            self.date_order or fields.Date.context_today(self))
