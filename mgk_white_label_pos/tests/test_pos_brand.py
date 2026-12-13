# -*- coding: utf-8 -*-
"""The brand reaches the POS: with the company data for the receipt, with the
session of the customer display, and through the two asset bundles."""

from odoo.tests import tagged
from odoo.tests.common import HttpCase, TransactionCase

MODULE = 'mgk_white_label_pos'


@tagged('post_install', '-at_install')
class TestPosBrand(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.config = cls.env['pos.config'].create({'name': 'Brand Till'})
        cls.config.company_id.wl_brand_name = 'Acme Cloud'

    def test_company_data_carries_the_brand(self):
        fields = self.env['res.company']._load_pos_data_fields(self.config.id)
        self.assertIn('wl_brand_label', fields)
        data = self.config.company_id.read(['wl_brand_label'])[0]
        self.assertEqual(data['wl_brand_label'], 'Acme Cloud')

    def test_customer_display_data_carries_the_brand(self):
        self.assertEqual(self.config._get_customer_display_data()['wl_brand_label'], 'Acme Cloud')

    def test_customer_display_brand_follows_the_user_language(self):
        self.env['res.lang']._activate_lang('ar_001')
        self.config.company_id.with_context(lang='ar_001').wl_brand_name = 'أكمي كلاود'
        user = self.env.ref('base.user_admin')
        user.lang = 'en_US'
        config = self.config.with_user(user).with_context(lang='ar_001').sudo()
        self.assertEqual(config._get_customer_display_data()['wl_brand_label'], 'Acme Cloud')

    def test_customer_display_falls_back_to_the_company_name(self):
        self.config.company_id.wl_brand_name = False
        self.assertEqual(self.config._get_customer_display_data()['wl_brand_label'],
                         self.config.company_id.name)

    def test_templates_reach_both_bundles(self):
        for bundle, suffix in (
            ('point_of_sale._assets_pos', 'static/src/app/order_receipt.xml'),
            ('point_of_sale.customer_display_assets', 'static/src/customer_display/customer_display.xml'),
        ):
            paths = [path for path, _full, _bundle, _modified
                     in self.env['ir.asset']._get_asset_paths(bundle, {})]
            self.assertTrue(any(path.endswith('%s/%s' % (MODULE, suffix)) for path in paths),
                            '%s is missing from %s' % (suffix, bundle))



@tagged('post_install', '-at_install')
class TestPosTab(HttpCase):

    def test_pos_tab_carries_the_brand(self):
        config = self.env['pos.config'].create({'name': 'Tab Till'})
        config.company_id.wl_brand_name = 'Acme Cloud'
        self.env['ir.config_parameter'].sudo().set_param('mgk_white_label.browser_title', 'True')
        config.open_ui()
        self.authenticate('admin', 'admin')
        response = self.url_open('/pos/ui?config_id=%d' % config.id)
        self.assertEqual(response.status_code, 200)
        self.assertIn('<title>Acme Cloud POS</title>', response.text)

    def test_pos_tab_follows_the_company_of_the_till(self):
        """Not the user's current company: the till's."""
        other = self.env['res.company'].create({'name': 'Beta Co', 'wl_brand_name': 'Beta Brand'})
        # A POS needs the journals a chart of accounts brings.
        self.env['account.chart.template'].try_loading('generic_coa', company=other, install_demo=False)
        self.env['ir.config_parameter'].sudo().set_param('mgk_white_label.browser_title', 'True')
        admin = self.env.ref('base.user_admin')
        admin.write({'company_ids': [(4, other.id)]})
        self.env.company.wl_brand_name = 'Acme Cloud'
        config = self.env['pos.config'].with_company(other).create({'name': 'Beta Till', 'company_id': other.id})
        config.with_company(other).open_ui()
        self.authenticate('admin', 'admin')
        response = self.url_open('/pos/ui?config_id=%d' % config.id)
        self.assertIn('<title>Beta Brand POS</title>', response.text)
