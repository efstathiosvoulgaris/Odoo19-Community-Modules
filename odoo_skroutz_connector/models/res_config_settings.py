# -*- coding: utf-8 -*-
from odoo import Command, api, fields, models
from odoo.exceptions import AccessError

_SECRET_FIELDS = ('skroutz_feed_token', 'skroutz_api_token', 'skroutz_webhook_secret')


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    skroutz_feed_token = fields.Char(
        string='Feed Token',
        config_parameter='skroutz.feed_token',
        groups='base.group_system',
        help='Optional secret token to protect the feed URL. '
             'Access: /skroutz/feed?token=YOUR_TOKEN',
    )
    skroutz_default_availability = fields.Selection(
        selection=[
            ('In stock', 'In stock (Express)'),
            ('Delivery 1 to 3 days', 'Delivery 1 to 3 days'),
            ('Delivery 4 to 6 days', 'Delivery 4 to 6 days'),
            ('Delivery up to 12 days', 'Delivery up to 12 days'),
        ],
        string='Default Availability (out of stock)',
        config_parameter='skroutz.default_availability',
        default='Delivery 1 to 3 days',
        help='Availability shown for products with 0 stock quantity.',
    )
    skroutz_include_zero_stock = fields.Boolean(
        string='Include 0-stock products',
        config_parameter='skroutz.include_zero_stock',
        default=True,
        help='If enabled, products with 0 stock are still included in the feed '
             'with quantity=0. Skroutz recommends keeping them for reactivation.',
    )
    skroutz_feed_url = fields.Char(
        string='Feed URL',
        compute='_compute_skroutz_feed_url',
    )
    skroutz_markup_type = fields.Selection(
        selection=[('percent', 'Percentage (%)'), ('fixed', 'Fixed amount')],
        string='Markup Type',
        config_parameter='skroutz.markup_type',
        default='percent',
    )
    skroutz_markup_value = fields.Float(
        string='Markup',
        config_parameter='skroutz.markup_value',
        help='Added to every feed price (VAT included). 0 = no markup.',
    )
    skroutz_markup_excluded_categ_ids = fields.Many2many(
        'product.category',
        relation='skroutz_markup_excluded_categ_rel',
        string='Categories Without Markup',
        help='Products in these categories (and their subcategories) keep their normal price.',
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if not self.env.is_admin():
            for name in _SECRET_FIELDS:
                res.pop(name, None)
        return res

    @api.model
    def get_values(self):
        res = super().get_values()
        if not self.env.is_admin():
            for name in _SECRET_FIELDS:
                res.pop(name, None)
        ids = self.env['ir.config_parameter'].sudo().get_param('skroutz.markup_excluded_categ_ids', '')
        categs = self.env['product.category'].browse(int(i) for i in ids.split(',') if i).exists()
        res['skroutz_markup_excluded_categ_ids'] = [Command.set(categs.ids)]
        return res

    def set_values(self):
        super().set_values()
        self.env['ir.config_parameter'].sudo().set_param(
            'skroutz.markup_excluded_categ_ids',
            ','.join(map(str, self.skroutz_markup_excluded_categ_ids.ids)))

    # ── Order Management (API) ────────────────────────────────────────────────

    skroutz_api_token = fields.Char(
        string='API Token',
        config_parameter='skroutz.api_token',
        groups='base.group_system',
        help='Bearer token generated from your Skroutz merchant panel (Merchants > Services > Skroutz Marketplace).',
    )
    skroutz_webhook_secret = fields.Char(
        string='Webhook Secret',
        config_parameter='skroutz.webhook_secret',
        groups='base.group_system',
        help='Required. Secret token embedded in the webhook URL: /skroutz/webhook/<secret>. '
             'Register the full URL (including the secret) in your Skroutz merchant panel. '
             'Skroutz does not sign webhook requests, so the URL token is the authentication. '
             'While it is empty, every webhook call is refused.',
    )


    def _get_public_base_url(self):
        """Return the public-facing base URL.

        web.base.url stores the last-seen internal URL, which on cloud/Odoo.sh
        databases is the container hostname (e.g. http://dev) rather than the
        real public domain. website.get_base_url() reads the website's domain
        field and always returns the correct public URL.
        """
        website = self.env['website'].sudo().search([], limit=1)
        if website:
            return website.get_base_url()
        return self.env['ir.config_parameter'].sudo().get_param('web.base.url', '')

    @api.depends('skroutz_feed_token')
    def _compute_skroutz_feed_url(self):
        base_url = self._get_public_base_url()
        for rec in self:
            if rec.skroutz_feed_token:
                rec.skroutz_feed_url = f"{base_url}/skroutz/feed?token={rec.skroutz_feed_token}"
            else:
                rec.skroutz_feed_url = f"{base_url}/skroutz/feed"

    def action_preview_skroutz_feed(self):
        if not self.env.is_admin():
            raise AccessError('Only administrators can open the feed.')
        base_url = self._get_public_base_url()
        token = self.env['ir.config_parameter'].sudo().get_param('skroutz.feed_token', '')
        url = f"{base_url}/skroutz/feed"
        if token:
            url += f"?token={token}"
        return {'type': 'ir.actions.act_url', 'url': url, 'target': 'new'}

    def action_download_skroutz_feed(self):
        if not self.env.is_admin():
            raise AccessError('Only administrators can download the feed.')
        base_url = self._get_public_base_url()
        token = self.env['ir.config_parameter'].sudo().get_param('skroutz.feed_token', '')
        url = f"{base_url}/skroutz/feed?download=1"
        if token:
            url += f"&token={token}"
        return {'type': 'ir.actions.act_url', 'url': url, 'target': 'new'}
