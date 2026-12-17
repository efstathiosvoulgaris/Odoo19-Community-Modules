from . import controllers
from . import models
from .terms import set_company_terms, set_cookie_policy, set_sale_emails_greek

TRANSFER_MESSAGE = (
    '<p>Κάντε κατάθεση του ποσού σε έναν από τους παρακάτω λογαριασμούς, με αιτιολογία τον αριθμό '
    'της παραγγελίας. Η παραγγελία αποστέλλεται μόλις εισπραχθεί η πληρωμή.</p><ul>'
    '<li>Alpha Bank: GR6501402300230002002017461</li>'
    '<li>Εθνική Τράπεζα: GR0201103980000039801047604</li>'
    '<li>Πειραιώς: GR9601715120006512137891983</li></ul>'
)

SHIPPING_NAME = 'Αποστολή με courier (ACS)'
SHIPPING_PRICE = 5.0  # what the customer pays, VAT included
SHIPPING_FREE_OVER = 100.0

# (name, url, sequence, page xmlid or None)
MENU = [
    ('Αρχική', '/home-skarlas', 0, 'skarlas_website.page_sk_home'),
    ('e-shop', '/shop', 1, None),
    ('Υπηρεσίες', '/services', 2, 'skarlas_website.page_sk_services'),
    ('Ψηφιακή Υπογραφή', '/psifiaki-ypografi', 3, 'skarlas_website.page_sk_digitalsignature'),
    ('Επικοινωνία', '/epikoinonia', 4, 'skarlas_website.page_sk_contact'),
]


def set_shipping(env):
    """One courier method: a fixed price with VAT, free above an order amount."""
    carrier = env['delivery.carrier'].search([('delivery_type', '=', 'fixed')], limit=1)
    carrier.ensure_one()
    carrier.with_context(lang='el_GR').write({
        'name': SHIPPING_NAME, 'fixed_price': SHIPPING_PRICE,
        'free_over': True, 'amount': SHIPPING_FREE_OVER,
    })
    carrier.product_id.product_tmpl_id.taxes_id = env.company.account_sale_tax_id


def post_init_hook(env):
    """Set up a new database for this site: terms of use and cookie bar, the main menu
    (without core's «Contact us», which would duplicate our contact page) and bank
    transfer as a payment method."""
    set_company_terms(env)
    set_cookie_policy(env)
    set_sale_emails_greek(env)
    set_shipping(env)
    Menu = env['website.menu']
    for website in env['website'].search([]):
        Menu.search([('website_id', '=', website.id), ('url', '=', '/contactus')]).unlink()
        for name, url, sequence, page_xmlid in MENU:
            menu = Menu.search([('website_id', '=', website.id), ('url', '=', url)], limit=1)
            if menu:
                menu.with_context(lang='el_GR').write({'name': name, 'sequence': sequence})
                continue
            vals = {'name': name, 'url': url, 'sequence': sequence,
                    'parent_id': website.menu_id.id, 'website_id': website.id}
            if page_xmlid:
                vals['page_id'] = env.ref(page_xmlid).id
            Menu.with_context(lang='el_GR').create(vals)

    transfer = env['payment.provider'].search([('custom_mode', '=', 'wire_transfer')], limit=1)
    transfer.ensure_one()
    bank = env['account.journal'].search(
        [('type', '=', 'bank'), ('company_id', '=', transfer.company_id.id)], limit=1)
    transfer.write({
        'state': 'enabled', 'is_published': True,
        'pending_msg': TRANSFER_MESSAGE, 'journal_id': bank.id,
    })
