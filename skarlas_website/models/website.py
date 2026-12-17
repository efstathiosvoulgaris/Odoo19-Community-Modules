from odoo import models


class Website(models.Model):
    _inherit = 'website'

    def _aade_checkout_ready(self):
        """The checkout AADE lookup runs only behind the captcha and with the company's AADE account."""
        icp = self.env['ir.config_parameter'].sudo()
        company = self.company_id.sudo()
        return bool(icp.get_param('cf.turnstile_site_key') and icp.get_param('cf.turnstile_secret_key')
                    and company.aade_username and company.aade_password)
