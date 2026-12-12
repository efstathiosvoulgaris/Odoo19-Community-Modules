# SKARLAS Website — Odoo 19 Community

Standard website module (NOT a theme module — no theme_ prefix, so it shows in Apps normally).

## Install / upgrade from the old attempt
1. Remove the old module first if it got installed: Apps → theme_eskarlas → Uninstall.
   Then delete /mnt/extra-addons/theme_eskarlas.
2. Copy skarlas_website into /mnt/extra-addons, restart the container.
3. Apps → Update Apps List → search "SKARLAS Website" → Install.
   (Or CLI: odoo -d test -i skarlas_website --stop-after-init ... as before.)

## Pages created (published)
- /home-skarlas — set as homepage when happy (Website settings → Homepage URL)
- /services
- /psifiaki-ypografi
- /epikoinonia

Also (2.x, merged from l10n_gr_eshop_legal): /terms, /politiki-aporritou,
/epistrofes-akyrosi, /apostoli-paradosi, /rma, /tropoi-pliromis, /cookie-policy
(Greek), /epikoinonia-efcharistoume; footer seller line read from the company;
terms checkbox; contact form on the core website form; Greek order emails with
terms links; one courier method (5,00 € incl. VAT, free from 100 €).

## Invoice or receipt (2.1.0)
`models/sale_order.py`: a sale order picks its myDATA journal from the customer —
no ΑΦΜ → Απόδειξη Λιανικής 11.1; GR business → Τιμολόγιο 1.1; EU → 1.2; third
country → 1.3 (same class rule as the invoice form). The checkout has no radio:
a customer who enters a ΑΦΜ (plus επωνυμία, Δ.Ο.Υ.) gets an invoice. Depends on
`l10n_gr_provider_base`. Upgrades run `migrations/<version>/post-migration.py`.

All content sits in #wrap .oe_structure → editable with the website builder.
Menu items, logo, real photos (striped placeholders), and /shop (eCommerce app)
still need wiring by hand — see comments in the pages.
