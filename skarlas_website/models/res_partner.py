# -*- coding: utf-8 -*-
from odoo import models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    def _get_frontend_writable_fields(self):
        """The checkout address form may save the tax office (Δ.Ο.Υ.) for invoices."""
        return super()._get_frontend_writable_fields() | {'doy'}
