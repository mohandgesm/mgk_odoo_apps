# -*- coding: utf-8 -*-
"""The browser side reaches the browser: every file is in its bundle, and the
systray entries sit where they are meant to."""

from odoo.tests import tagged
from odoo.tests.common import TransactionCase

MODULE = 'mgk_white_label'


@tagged('post_install', '-at_install')
class TestAssets(TransactionCase):

    def _paths(self, bundle):
        return [(path, full_path) for path, full_path, _bundle, _modified
                in self.env['ir.asset']._get_asset_paths(bundle, {})]

    def _index(self, paths, suffix):
        for index, (path, _full_path) in enumerate(paths):
            if path.endswith('%s/%s' % (MODULE, suffix)):
                return index
        self.fail('%s is missing' % suffix)

    def _source(self, suffix):
        paths = self._paths('web.assets_backend')
        with open(paths[self._index(paths, suffix)][1], encoding='utf-8') as handle:
            return handle.read()

    def test_backend_bundle_ships_every_file(self):
        paths = self._paths('web.assets_backend')
        for suffix in (
            'static/src/scss/brand_mark.scss',
            'static/src/scss/systray.scss',
            'static/src/js/title_service.js',
            'static/src/js/user_menu.js',
            'static/src/js/debug_mode_systray.js',
            'static/src/xml/debug_mode_systray.xml',
            'static/src/js/lang_switch_systray.js',
            'static/src/xml/lang_switch_systray.xml',
            'static/src/js/brand_preview.js',
            'static/src/xml/brand_preview.xml',
        ):
            self._index(paths, suffix)

    def test_frontend_bundle_ships_the_brand_style(self):
        self._index(self._paths('web.assets_frontend'), 'static/src/scss/brand_mark.scss')

    def test_tour_is_in_the_test_bundle(self):
        self._index(self._paths('web.assets_tests'), 'static/tests/tours/lang_switch_tour.js')

    def test_templates_load_after_their_components(self):
        paths = self._paths('web.assets_backend')
        for name in ('debug_mode_systray', 'lang_switch_systray', 'brand_preview'):
            self.assertLess(self._index(paths, 'static/src/js/%s.js' % name),
                            self._index(paths, 'static/src/xml/%s.xml' % name))

    def test_systray_order_and_gates(self):
        """The navbar renders the highest sequence first and the user menu (0)
        last: language switch (2), then developer mode (1), then the user."""
        debug = self._source('static/src/js/debug_mode_systray.js')
        lang = self._source('static/src/js/lang_switch_systray.js')
        self.assertIn('{ sequence: 1 }', debug)
        self.assertIn('{ sequence: 2 }', lang)
        self.assertIn('user.isAdmin && Boolean(session.mgk_white_label?.debug_systray)', debug)
        self.assertIn('session.mgk_white_label?.lang_systray', lang)
