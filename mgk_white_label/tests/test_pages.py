# -*- coding: utf-8 -*-
"""What a visitor actually receives: the login page, the portal footer, the
favicon route and the browser tab."""

import base64

from odoo.tests import tagged
from odoo.tests.common import HttpCase

# A 1x1 PNG, enough for the favicon route to have something to serve.
PNG_1X1 = base64.b64encode(bytes.fromhex(
    '89504e470d0a1a0a0000000d4948445200000001000000010806000000'
    '1f15c4890000000d49444154789c6360000002000154a24f5d00000000'
    '49454e44ae426082'))


@tagged('post_install', '-at_install')
class TestPages(HttpCase):

    def setUp(self):
        super().setUp()
        self.company = self.env.ref('base.main_company')
        self.company.write({
            'wl_brand_name': 'Acme Cloud',
            'wl_brand_url': 'https://acme.example',
            'wl_brand_animation': 'shimmer',
            'wl_favicon': False,
        })
        self.env['ir.config_parameter'].sudo().set_param('mgk_white_label.browser_title', 'True')
        # With Website installed the login page is a website page: its title,
        # favicon and footer are the website's, and the brand shows in the
        # website footer instead of the login card.
        self.website = 'website' in self.env

    def _login_page(self, query=''):
        response = self.url_open('/web/login' + query)
        self.assertEqual(response.status_code, 200)
        return response.text

    # -- login page ----------------------------------------------------

    def test_login_footer_shows_the_brand(self):
        page = self._login_page()
        if not self.website:
            self.assertIn('o_wl_login_footer', page)
        self.assertIn('href="https://acme.example"', page)
        self.assertIn('o_wl_anim_shimmer', page)
        self.assertIn('>Acme Cloud</a>', page)
        self.assertNotIn('utm_medium=auth', page, "the Odoo link of the footer is gone")

    def test_login_tab_title_is_the_brand(self):
        if self.website:
            self.skipTest("Website names its own pages")
        self.assertIn('<title>Acme Cloud</title>', self._login_page())

    def test_tab_title_switch_off_restores_odoo(self):
        if self.website:
            self.skipTest("Website names its own pages")
        self.env['ir.config_parameter'].sudo().set_param('mgk_white_label.browser_title', False)
        self.assertIn('<title>Odoo</title>', self._login_page())

    def test_database_manager_link_only_in_developer_mode(self):
        self.assertNotIn('/web/database/manager', self._login_page())
        if not self.website:  # Website's login page has no such link at all
            self.assertIn('/web/database/manager', self._login_page('?debug=1'))

    def test_no_superuser_button_even_in_developer_mode(self):
        self.assertNotIn('/web/become', self._login_page('?debug=1'))

    def test_wave_renders_one_span_per_letter(self):
        self.company.write({'wl_brand_name': 'Abc', 'wl_brand_animation': 'wave'})
        page = self._login_page()
        self.assertIn('<span class="o_wl_char" style="--wl-i: 0">A</span>'
                      '<span class="o_wl_char" style="--wl-i: 1">b</span>', page)

    def test_brand_without_link_is_plain_text(self):
        self.company.wl_brand_url = False
        page = self._login_page()
        self.assertIn('<span dir="auto" class="o_wl_brand o_wl_anim_shimmer"', page)
        self.assertNotIn('href="https://acme.example"', page)

    # -- portal / website footer -------------------------------------------

    def test_brand_promotion_drops_the_odoo_badge_and_advert(self):
        html = str(self.env['ir.qweb'].with_company(self.company)._render(
            'web.brand_promotion_message', {'_message': 'Create a free website', '_utm_medium': 'website'}))
        self.assertIn('Acme Cloud', html)
        self.assertNotIn('odoo_logo_tiny', html)
        self.assertNotIn('Create a free website', html)

    # -- session -------------------------------------------------------

    def test_session_info_carries_the_switches_for_internal_users(self):
        self.authenticate('admin', 'admin')
        info = self.make_jsonrpc_request('/web/session/get_session_info')
        block = info['mgk_white_label']
        self.assertEqual(block['brand'], 'Acme Cloud')
        for key in ('browser_title', 'clean_user_menu', 'debug_systray', 'lang_systray'):
            self.assertIn(key, block)

    def test_session_info_has_no_switches_for_portal_users(self):
        portal = self.env['res.users'].create({
            'name': 'Portal Visitor', 'login': 'wl_portal', 'password': 'wl_portal_pw1',
            'groups_id': [(6, 0, [self.env.ref('base.group_portal').id])],
        })
        self.authenticate(portal.login, 'wl_portal_pw1')
        info = self.make_jsonrpc_request('/web/session/get_session_info')
        self.assertNotIn('mgk_white_label', info)

    # -- favicon -------------------------------------------------------

    def test_favicon_route_without_icon_redirects_to_the_default(self):
        response = self.url_open('/mgk_white_label/favicon/%d' % self.company.id, allow_redirects=False)
        self.assertIn(response.status_code, (302, 303))
        self.assertTrue(response.headers['Location'].endswith('/web/static/img/favicon.ico'))

    def test_favicon_is_served_to_anonymous_visitors(self):
        self.company.wl_favicon = PNG_1X1
        if not self.website:  # a website shows its own favicon
            self.assertIn('/mgk_white_label/favicon/%d?unique=' % self.company.id, self._login_page())
        response = self.url_open('/mgk_white_label/favicon/%d' % self.company.id)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, base64.b64decode(PNG_1X1))

    def test_favicon_of_an_unknown_company_is_the_default(self):
        response = self.url_open('/mgk_white_label/favicon/999999', allow_redirects=False)
        self.assertIn(response.status_code, (302, 303))
