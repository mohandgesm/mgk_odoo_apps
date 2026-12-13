# -*- coding: utf-8 -*-
from odoo import models


class PosConfig(models.Model):
    _inherit = 'pos.config'

    def _get_customer_display_data(self):
        # The customer display is a separate public page that never loads the
        # POS data: its brand comes with the session info the page is served with.
        # Same language as the page itself, which the controller takes from the
        # user, not from the website's language cookie.
        data = super()._get_customer_display_data()
        company = self.company_id.sudo()
        lang = self.env.user.lang or company.partner_id.lang
        data['wl_brand_label'] = company.with_context(lang=lang).wl_brand_label
        return data
