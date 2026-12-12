from lxml import etree

from odoo import SUPERUSER_ID, api
from odoo.tools import file_path

from odoo.addons.skarlas_website import set_shipping


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    set_shipping(env)
    # pages.xml is noupdate: push the new shipping page text into the existing view
    tree = etree.parse(file_path('skarlas_website/data/pages.xml'))
    arch = tree.xpath('//record[@id="page_shipping"]/field[@name="arch"]/*')[0]
    env.ref('skarlas_website.page_shipping').view_id.arch = etree.tostring(arch, encoding='unicode')
