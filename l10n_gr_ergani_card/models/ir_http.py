from urllib.parse import quote

import werkzeug.exceptions

from odoo import models
from odoo.http import SessionExpiredException, request

GATE_URL = '/ergani/gate'


# Public routes that serve back-office files under the session user.
GATED_PUBLIC_PREFIXES = ('/web/content', '/web/image')


def _ergani_pos_open():
    """True while the POS this browser opened still has an open session.
    The POS page (/pos/ui/<config>) records its config in the server-side
    session; a client header cannot set it. Joining a till someone else
    opened works, because the check is per config, not per user."""
    config_id = request.session.get('ergani_pos_config')
    if not config_id or 'pos.session' not in request.env:
        return False
    return bool(request.env['pos.session'].sudo().search_count([
        ('config_id', '=', config_id),
        ('state', 'in', ('opening_control', 'opened', 'closing_control')),
    ], limit=1))


def _ergani_remember_pos():
    """On the POS page load, remember which till this browser runs."""
    req = request.httprequest
    parts = (req.path or '').split('/')  # ['', 'pos', 'ui', '<config>', ...]
    config_id = parts[3] if len(parts) > 3 and parts[2] in ('ui', 'web') else req.args.get('config_id')
    if config_id and str(config_id).isdigit():
        request.session['ergani_pos_config'] = int(config_id)


def _ergani_exempt_path():
    """Never gated (DESIGN §5.4): the POS and anything it calls while its
    till is open, and the gate itself."""
    path = request.httprequest.path or ''
    if path.startswith('/ergani/'):
        return True
    if path.startswith('/pos/'):
        _ergani_remember_pos()
        return True
    return _ergani_pos_open()


class IrHttp(models.AbstractModel):
    _inherit = 'ir.http'

    @classmethod
    def _authenticate(cls, endpoint):
        super()._authenticate(endpoint)
        routing = endpoint.routing
        if routing.get('ergani_gate_allowed'):
            return
        if routing.get('auth') != 'user' and not (
                request.session.uid
                and request.httprequest.path.startswith(GATED_PUBLIC_PREFIXES)):
            return
        if _ergani_exempt_path() or not cls._ergani_gate_required():
            return
        if routing.get('type') == 'http':
            werkzeug.exceptions.abort(request.redirect(
                GATE_URL + '?redirect=' + quote(request.httprequest.full_path)))
        raise SessionExpiredException('ΕΡΓΑΝΗ: απαιτείται χτύπημα κάρτας')

    @classmethod
    def _ergani_gate_required(cls):
        """True while the logged-in user still has to punch «Προσέλευση».
        Looked up on every request (two indexed reads, no session cache):
        enabling an employee takes effect at once, and a «Αποχώρηση» on
        another computer is seen at once."""
        user = request.env['res.users'].sudo().browse(request.env.uid)
        if not user or user.share:
            return False
        emp = user.employee_id
        if not emp or not emp._ergani_required():
            return False
        return not emp._ergani_open_in_card()

    def session_info(self):
        info = super().session_info()
        emp = self.env.user.sudo().employee_id
        info['ergani_in'] = bool(emp and emp._ergani_required() and emp._ergani_open_in_card())
        return info
