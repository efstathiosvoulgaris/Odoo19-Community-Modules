# -*- coding: utf-8 -*-
import hmac
import json
import logging
import time
from datetime import datetime
from xml.etree.ElementTree import Element, SubElement, tostring

from odoo.http import request, route, Response, Controller

_logger = logging.getLogger(__name__)

# Built feeds, per worker: {(db, include_zero, availabilities): (built_at, xml)}.
# ~4600 products take seconds to render, and the URL is public — without this
# a handful of requests at once ties up every worker.
_FEED_CACHE = {}
FEED_CACHE_SECONDS = 15 * 60


def _feed_price(product, markup):
    """Skroutz price with VAT plus the feed markup, unless the product or its
    category is excluded. markup = (type, value, excluded category ids)."""
    price = product._get_skroutz_price_with_vat()
    mtype, value, excluded = markup
    if not value or product.skroutz_no_markup or product.categ_id.id in excluded:
        return price
    return price * (1 + value / 100) if mtype == 'percent' else price + value


def _build_product_element(product, default_avail, in_stock_avail, markup):
    """Build a <product> XML element for a product.template record."""
    p = Element('product')

    def add(tag, value):
        el = SubElement(p, tag)
        el.text = str(value) if value is not None else ''

    # Required
    add('id', product.id)
    add('name', product.name or '')
    add('link', product._get_skroutz_product_url())
    add('image', product._get_image_url())

    for img_url in product._get_additional_image_urls():
        add('additionalimage', img_url)

    add('category', product.skroutz_category_path)
    add('price_with_vat', f"{_feed_price(product, markup):.2f}")
    add('vat', f"{product._get_skroutz_vat_rate():.2f}")
    add('availability', product._get_skroutz_availability(default_avail, in_stock_avail))

    manufacturer = product.brand_id.name if 'brand_id' in product._fields and product.brand_id else 'N/A'
    add('manufacturer', manufacturer)
    add('mpn', product.skroutz_mpn or '')
    if product.barcode:
        add('ean', product.barcode)
    add('description', product.description_sale or product.description or product.name or '')
    add('quantity', int(max(0, product.qty_available)))

    # Optional
    weight = product._get_skroutz_weight()
    if weight:
        add('weight', weight)
    if product.skroutz_size:
        add('size', product.skroutz_size)
    if product.skroutz_color:
        add('color', product.skroutz_color)
    if product.skroutz_season:
        add('season', product.skroutz_season)
    if product.skroutz_size_fit:
        add('size_fit', product.skroutz_size_fit)
    if product.skroutz_outlet:
        add('outlet', 'Y')
    if product.skroutz_shipping_cost:
        add('shipping_costs', f"{product.skroutz_shipping_cost:.2f}")

    return p


def _generate_xml(products, default_avail, in_stock_avail, markup):
    """Generate the full Skroutz XML feed string."""
    root = Element('mywebstore')
    created = SubElement(root, 'created_at')
    created.text = datetime.now().strftime('%Y-%m-%d %H:%M')
    products_el = SubElement(root, 'products')

    for product in products:
        try:
            products_el.append(_build_product_element(product, default_avail, in_stock_avail, markup))
        except Exception as e:
            _logger.warning("Skroutz feed: skipping product %s (%s): %s",
                            product.id, product.name, e)

    xml_body = tostring(root, encoding='unicode')
    return f'<?xml version="1.0" encoding="UTF-8"?>{xml_body}'


class SkroutzFeedController(Controller):

    @staticmethod
    def _get_markup(config):
        """(type, value, frozenset of excluded category ids incl. subcategories)."""
        mtype = config.get_param('skroutz.markup_type', 'percent')
        try:
            value = float(config.get_param('skroutz.markup_value') or 0)
        except ValueError:
            value = 0.0
        excluded = frozenset()
        raw = config.get_param('skroutz.markup_excluded_categ_ids', '')
        Category = request.env['product.category'].sudo()
        categs = Category.browse(int(i) for i in raw.split(',') if i.strip().isdigit()).exists()
        if value and categs:
            excluded = frozenset(Category.search([('id', 'child_of', categs.ids)]).ids)
        return mtype, value, excluded

    @route('/skroutz/feed', type='http', auth='public', csrf=False, sitemap=False)
    def skroutz_feed(self, token=None, download=None, **kwargs):
        """Serve the Skroutz XML product feed."""
        config = request.env['ir.config_parameter'].sudo()

        # Token check (optional)
        required_token = config.get_param('skroutz.feed_token', '')
        if required_token and not hmac.compare_digest(token or '', required_token):
            return Response('Unauthorized', status=401, content_type='text/plain')

        include_zero = config.get_param('skroutz.include_zero_stock', 'True').lower() in ('1', 'true', 'yes')

        domain = [('is_published', '=', True), ('skroutz_mpn', '!=', False)]
        if not include_zero:
            domain.append(('qty_available', '>', 0))

        default_avail = config.get_param('skroutz.default_availability', 'Delivery 1 to 3 days')
        in_stock_avail = config.get_param('skroutz.in_stock_availability', 'In stock')
        markup = self._get_markup(config)
        # Markup is in the key so a settings change shows up at once, not after 15 min.
        key = (request.env.cr.dbname, include_zero, default_avail, in_stock_avail, markup)
        built_at, xml_content = _FEED_CACHE.get(key, (0, None))
        if xml_content is None or time.monotonic() - built_at > FEED_CACHE_SECONDS:
            products = request.env['product.template'].sudo().search(domain, order='id')
            xml_content = _generate_xml(products, default_avail, in_stock_avail, markup)
            _FEED_CACHE[key] = (time.monotonic(), xml_content)

        headers = {
            'Content-Type': 'application/xml; charset=utf-8',
            'Cache-Control': 'no-cache',
        }
        if download:
            headers['Content-Disposition'] = 'attachment; filename="skroutz_feed.xml"'

        return Response(xml_content, status=200, headers=headers)

    @route(['/skroutz/webhook', '/skroutz/webhook/<string:token>'],
           type='http', auth='public', csrf=False, sitemap=False, methods=['POST'])
    def skroutz_webhook(self, token=None, **kwargs):
        """Receive Skroutz order event notifications.

        Skroutz does not sign webhook requests (the only headers sent are
        Content-Type and User-Agent), so authentication is done via a secret
        token embedded in the URL path: /skroutz/webhook/<secret>.
        Register the full URL (including the secret) in the Skroutz merchant
        panel. Without a configured secret every call is refused: the body is
        trusted and applied with sudo, so an open URL would let anyone create
        or alter orders.
        """
        raw_body = request.httprequest.get_data()

        config = request.env['ir.config_parameter'].sudo()
        webhook_secret = config.get_param('skroutz.webhook_secret', '')
        if not webhook_secret:
            _logger.warning("Skroutz webhook: refused — no webhook secret is configured.")
            return Response('Forbidden', status=403, content_type='text/plain')
        if not hmac.compare_digest(token or '', webhook_secret):
            _logger.warning("Skroutz webhook: invalid or missing URL token.")
            return Response('Forbidden', status=403, content_type='text/plain')

        try:
            payload = json.loads(raw_body)
        except (ValueError, TypeError):
            return Response('Bad Request', status=400, content_type='text/plain')

        order_data = payload.get('order') or {}
        order_code = order_data.get('code', '')
        if not order_code:
            return Response('Bad Request: missing order.code', status=400, content_type='text/plain')

        try:
            request.env['skroutz.order'].sudo()._create_or_update_from_webhook(
                order_code, order_data=order_data
            )
        except Exception:
            _logger.exception("Skroutz webhook: error processing order %s", order_code)
            # Return 500 so Skroutz retries the delivery (up to 4 times within 20 minutes).
            return Response('Internal Server Error', status=500, content_type='text/plain')

        return Response('OK', status=200, content_type='text/plain')
