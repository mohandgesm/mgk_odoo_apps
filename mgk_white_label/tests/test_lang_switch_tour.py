# -*- coding: utf-8 -*-
"""The language switch, pressed in a real browser by a plain internal user."""

from odoo.tests import tagged
from odoo.tests.common import HttpCase


@tagged('post_install', '-at_install')
class TestLangSwitchTour(HttpCase):

    def setUp(self):
        super().setUp()
        self.env['res.lang']._activate_lang('ar_001')
        if self.env['res.lang'].search_count([]) != 2:
            # The tour drives the single button, which needs exactly two
            # languages; a database with more shows the dropdown instead.
            self.skipTest("the database has more than English and Arabic active")
        self.env['ir.config_parameter'].sudo().set_param('mgk_white_label.lang_systray', 'True')
        self.tour_user = self.env['res.users'].create({
            'name': 'Lang Switch Tour',
            'login': 'wl_lang_switch_tour',
            'password': 'wl_lang_switch_tour',
            'lang': 'en_US',
            'groups_id': [(6, 0, [self.env.ref('base.group_user').id])],
        })

    def test_pressing_the_switch_turns_the_interface_arabic(self):
        self.start_tour('/odoo', 'mgk_white_label_lang_switch_tour', login='wl_lang_switch_tour')
        self.tour_user.invalidate_recordset(['lang'])
        self.assertEqual(self.tour_user.lang, 'ar_001')
