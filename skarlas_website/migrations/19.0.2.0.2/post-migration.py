from odoo import SUPERUSER_ID, api

from odoo.addons.skarlas_website.terms import set_cookie_policy, set_sale_emails_greek


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    set_cookie_policy(env)
    set_sale_emails_greek(env)
