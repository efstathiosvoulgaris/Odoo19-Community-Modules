import time

from odoo import _, http
from odoo.exceptions import UserError
from odoo.http import request

LOOKUPS_PER_HOUR = 5
# ponytail: per-worker memory, so the real cap is LOOKUPS_PER_HOUR x workers; a DB table if that matters
_LOOKUPS = {}  # ip -> [count, window_start]


class AadeCheckout(http.Controller):

    @http.route('/shop/aade_lookup', type='jsonrpc', auth='public', website=True, methods=['POST'])
    def aade_lookup(self, vat, turnstile_token):
        """Fill the checkout's invoice fields from AADE. It runs on the company's AADE
        account, so only for a visitor with a cart, behind the captcha, a few times an hour."""
        if not request.cart or not request.website._aade_checkout_ready():
            return {'error': _('Η αναζήτηση δεν είναι διαθέσιμη.')}
        ip = request.httprequest.remote_addr
        now = time.time()
        for key, (_count, start) in list(_LOOKUPS.items()):
            if now - start > 3600:
                del _LOOKUPS[key]
        entry = _LOOKUPS.setdefault(ip, [0, now])
        if entry[0] >= LOOKUPS_PER_HOUR:
            return {'error': _('Πολλές αναζητήσεις. Συμπληρώστε τα στοιχεία με το χέρι ή δοκιμάστε αργότερα.')}
        if request.env['ir.http']._verify_turnstile_token(ip, turnstile_token, 'aade_lookup') != 'is_human':
            return {'error': _('Ο έλεγχος ασφαλείας απέτυχε. Δοκιμάστε ξανά.')}
        entry[0] += 1
        try:
            result = request.env['res.partner'].sudo()._aade_fetch(request.website.company_id, str(vat)[:20])
        except UserError:
            return {'error': _('Δεν βρέθηκαν στοιχεία για αυτό το ΑΦΜ.')}
        vals = result['vals']
        # Only what the address form asks for; activity and legal status stay in the back office.
        return {
            'vat': vals['vat'],
            'company_name': vals['eponymia'] or vals.get('name') or '',
            'street': ' '.join(filter(None, [vals['street'], vals['arithmos_odou']])),
            'zip': vals['zip'] or '',
            'city': vals['city'] or '',
            'doy': vals['doy'] or '',
            'warning': result['message'] if result['type'] == 'warning' else '',
        }
