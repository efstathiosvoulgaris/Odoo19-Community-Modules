{
    'name': 'SKARLAS Website',
    'summary': 'Website design for eskarlas.gr',
    'category': 'Website',
    'version': '19.0.2.2.0',
    'author': 'eskarlas.gr',
    'license': 'LGPL-3',
    'depends': ['website_sale', 'account', 'l10n_gr_partner', 'l10n_gr_provider_base',
                'aade_vat_lookup', 'website_cf_turnstile'],
    'post_init_hook': 'post_init_hook',
    'data': [
        'views/product_terms.xml',
        'data/pages.xml',
        'data/website.xml',
        'views/eshop_templates.xml',
        'views/customizations.xml',
        'views/redirects.xml',
        'views/pages/home.xml',
        'views/pages/services.xml',
        'views/pages/digitalsignature.xml',
        'views/pages/contact.xml',
        'views/pages/rma.xml',
        'views/pages/payment.xml',
    ],
    'assets': {
        'web._assets_primary_variables': [
            'skarlas_website/static/src/scss/primary_variables.scss',
        ],
        'web.assets_frontend': [
            'skarlas_website/static/src/scss/theme.scss',
            'skarlas_website/static/src/js/aade_checkout.js',
        ],
    },
}
