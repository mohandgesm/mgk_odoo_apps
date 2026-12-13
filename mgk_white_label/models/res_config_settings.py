# -*- coding: utf-8 -*-
"""Settings for the brand and for the interface switches.

The brand itself is per company (``related`` to ``res.company``); the switches
are database-wide ``ir.config_parameter`` flags, switched on at install by
``data/ir_config_parameter_data.xml``. A boolean ``config_parameter`` deletes
its key when unticked, which is why "on" has to be the stored value and the
default comes from data rather than from the field.
"""

from odoo import fields, models

#: ``ir.config_parameter`` keys of the interface switches, read back into the
#: page by ``ir_http.session_info``.
PARAM_BROWSER_TITLE = 'mgk_white_label.browser_title'
PARAM_CLEAN_USER_MENU = 'mgk_white_label.clean_user_menu'
PARAM_DEBUG_SYSTRAY = 'mgk_white_label.debug_systray'
PARAM_LANG_SYSTRAY = 'mgk_white_label.lang_systray'
PARAM_MAIL_FOOTER = 'mgk_white_label.mail_footer'


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    wl_brand_name = fields.Char(related='company_id.wl_brand_name', readonly=False)
    wl_brand_url = fields.Char(related='company_id.wl_brand_url', readonly=False)
    wl_brand_color = fields.Char(related='company_id.wl_brand_color', readonly=False)
    wl_brand_animation = fields.Selection(related='company_id.wl_brand_animation', readonly=False)
    wl_favicon = fields.Binary(related='company_id.wl_favicon', readonly=False)

    wl_browser_title = fields.Boolean(
        string="Brand in the Browser Tab", config_parameter=PARAM_BROWSER_TITLE,
        help="Show the brand instead of \"Odoo\" in the title of the browser tab.")
    wl_clean_user_menu = fields.Boolean(
        string="Hide Odoo Links in the User Menu", config_parameter=PARAM_CLEAN_USER_MENU,
        help="Remove Documentation, Support and My Odoo.com Account from the user menu.")
    wl_debug_systray = fields.Boolean(
        string="Developer Mode Button", config_parameter=PARAM_DEBUG_SYSTRAY,
        help="A button in the top bar, for administrators only: click for developer "
             "mode, double click for developer mode with assets.")
    wl_lang_systray = fields.Boolean(
        string="Language Switch", config_parameter=PARAM_LANG_SYSTRAY,
        help="A button in the top bar for every user, to change the interface "
             "language in one click.")
    wl_mail_footer = fields.Boolean(
        string="Brand in E-mails", config_parameter=PARAM_MAIL_FOOTER,
        help="Replace the \"Powered by Odoo\" link at the bottom of outgoing e-mails "
             "with the brand of the sending company.")
