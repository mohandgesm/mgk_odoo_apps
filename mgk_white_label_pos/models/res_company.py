# -*- coding: utf-8 -*-
from odoo import api, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    @api.model
    def _load_pos_data_fields(self, config_id):
        # The POS reads its company once, at load: the brand travels with it
        # and the receipt template reads it from there.
        return super()._load_pos_data_fields(config_id) + ['wl_brand_label']
