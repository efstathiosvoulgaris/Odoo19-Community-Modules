from odoo import SUPERUSER_ID, api

from odoo.addons.skarlas_website.terms import set_sale_emails_greek


def migrate(cr, version):
    set_sale_emails_greek(api.Environment(cr, SUPERUSER_ID, {}))
