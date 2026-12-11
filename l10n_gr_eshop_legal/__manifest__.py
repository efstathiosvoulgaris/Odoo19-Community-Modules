# -*- coding: utf-8 -*-
{
    'name': 'Greek eShop: Legal Pages',
    'version': '1.3',
    'category': 'Website/Website',
    'summary': 'Terms of use, privacy, returns and shipping pages for a Greek eShop, filled from the company data',
    'description': (
        'Generic Greek texts for the pages every online shop must have, so a new '
        'shop starts with them instead of with a broken «Terms» link.\n\n'
        '* /terms — terms of use (company terms as web page, written once on install; '
        'later edits in Settings > Invoicing are kept).\n'
        '* /politiki-aporritou, /epistrofes-akyrosi, /apostoli-paradosi — normal website '
        'pages (editable with the website editor); the seller\'s details are read from '
        'the company, so they follow it.\n\n'
        'The texts are generic and follow the usual Greek consumer-protection '
        'rules. They are a starting point: the shop owner\'s accountant or lawyer '
        'must review them (delivery times, costs, exceptions) before the shop goes live.\n\n'
        'Changelog\n'
        '---------\n'
        '* 1.0 — first version.\n'
        '* 1.1 — Checkout «I agree to the terms» checkbox (Greek), legal links in the footer, '
        'cookie bar switched on (Odoo creates its /cookie-policy page).\n'
        '* 1.2 — Checkout address: phone asked as mobile, tax office (Δ.Ο.Υ.) field for invoices; '
        'shipping link on the product page.\n'
        '* 1.3 — Cookie bar links to the Greek privacy page.'
    ),
    'author': 'Efstathios Voulgaris',
    'publisher': 'Efstathios Voulgaris',
    'support': 'efstathiosvoulgaris@gmail.com',
    'license': 'LGPL-3',
    'depends': ['website_sale', 'account', 'l10n_gr_partner'],
    'data': ['data/pages.xml', 'data/website.xml', 'views/templates.xml'],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'auto_install': False,
}
