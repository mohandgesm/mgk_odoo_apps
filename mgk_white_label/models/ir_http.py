# -*- coding: utf-8 -*-
"""Hand the interface switches and the brand to the web client.

``session_info`` is written into the page by the server, ahead of the asset
bundles, so the systray buttons, the user menu and the tab title can read it
synchronously when they register: none of them has to wait for an RPC.
"""

from odoo import models

from .res_config_settings import (
    PARAM_BROWSER_TITLE,
    PARAM_CLEAN_USER_MENU,
    PARAM_DEBUG_SYSTRAY,
    PARAM_LANG_SYSTRAY,
)

#: Key of the white-label block in session_info, read by the JS in static/src/js.
SESSION_KEY = 'mgk_white_label'


class IrHttp(models.AbstractModel):
    _inherit = 'ir.http'

    def session_info(self):
        info = super().session_info()
        if self.env.user._is_internal():
            params = self.env['ir.config_parameter'].sudo()
            info[SESSION_KEY] = {
                'brand': self.env.company.sudo().wl_brand_label,
                'browser_title': bool(params.get_param(PARAM_BROWSER_TITLE)),
                'clean_user_menu': bool(params.get_param(PARAM_CLEAN_USER_MENU)),
                'debug_systray': bool(params.get_param(PARAM_DEBUG_SYSTRAY)),
                'lang_systray': bool(params.get_param(PARAM_LANG_SYSTRAY)),
            }
        return info
