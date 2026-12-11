def post_init_hook(env):
    """The site has its own contact page: drop the core «Contact us» menu item
    (it redirects there anyway) and name the home item in Greek."""
    env['website.menu'].search([('url', '=', '/contactus'), ('website_id', '!=', False)]).unlink()
    env['website.menu'].search([('url', '=', '/home-skarlas'), ('website_id', '!=', False)]).with_context(
        lang='el_GR').write({'name': 'Αρχική'})
