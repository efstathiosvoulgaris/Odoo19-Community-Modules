from odoo import api, models
from odoo.addons.l10n_gr_provider_base.models.gr_mydata import partner_class

# customer class -> myDATA type of the journal the order invoices in
INVOICE_TYPE = {'retail': '11.1', 'b2b': '1.1', 'eu': '1.2', 'third': '1.3'}


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    @api.depends('partner_id', 'company_id', 'partner_id.vat',
                 'partner_id.country_id', 'partner_id.is_company')
    def _compute_journal_id(self):
        # Only quotations follow the customer; confirmed orders keep their journal.
        quotes = self.filtered(lambda o: o.state in ('draft', 'sent'))
        for order in self - quotes:
            order.journal_id = order.journal_id
        super(SaleOrder, quotes)._compute_journal_id()
        eu = self.env.ref('base.europe')
        eu_codes = set(eu.country_ids.mapped('code')) - {'GR'}
        for order in quotes:
            if not order.partner_id or not order.company_id._l10n_gr_prov_active():
                continue
            partner = order.partner_id
            cls = partner_class(partner.is_company, partner.country_id.code,
                                eu_codes, bool(partner.vat))
            order.journal_id = self.env['account.journal'].search([
                ('company_id', '=', order.company_id.id),
                ('type', '=', 'sale'),
                ('l10n_gr_edi_inv_type_default', '=', INVOICE_TYPE[cls]),
            ], limit=1)
