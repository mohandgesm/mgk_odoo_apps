# -*- coding: utf-8 -*-
{
    'name': 'White Label Branding: Replace Powered by Odoo',
    'version': '18.0.1.0.0',
    'category': 'Extra Tools',
    'summary': 'Replace "Powered by Odoo" with your own brand and an animation of '
               'your choice, on the login page, portal, website, emails and POS',
    'description': """
White Label Branding
====================
Put your own name where Odoo puts its own, and pick how it moves.

* "Powered by Odoo" becomes "Powered by <your brand>" on the login page, the
  portal and website footer, the portal record sidebar, the survey pages and
  every outgoing e-mail; the Point of Sale receipt and customer display follow
  through the ``mgk_white_label_pos`` bridge.
* Six animations for the brand (fade, shimmer, glow, typewriter, wave,
  gradient flow), with a live preview in Settings. Visitors who asked their
  system for reduced motion get the static brand.
* Per company: brand name (translatable), link, colour, animation and favicon,
  each falling back to the company itself when left empty.
* Browser tab title and favicon carry the brand instead of "Odoo".
* User menu without the Documentation, Support and odoo.com account links.
* Developer mode button in the top bar, for administrators: click for debug,
  double click for debug with assets.
* Language switch in the top bar for every user: one tap between two
  languages, a list in each language's own name when there are more.
* Safer login page: the database manager link only in developer mode, and no
  "Log in as superuser" button.

Every switch can be turned off from Settings, and everything is translated to
Arabic.
""",
    'author': 'Mohand GK',
    'support': 'mohandgesm8420@gmail.com',
    'license': 'OPL-1',
    'price': 9.0,
    'currency': 'EUR',
    'depends': ['base_setup', 'web', 'mail', 'portal', 'auth_signup'],
    'data': [
        'data/ir_config_parameter_data.xml',
        'views/brand_templates.xml',
        'views/res_config_settings_views.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'mgk_white_label/static/src/scss/brand_mark.scss',
        ],
        'web.assets_backend': [
            'mgk_white_label/static/src/scss/brand_mark.scss',
            'mgk_white_label/static/src/scss/systray.scss',
            'mgk_white_label/static/src/js/title_service.js',
            'mgk_white_label/static/src/js/user_menu.js',
            'mgk_white_label/static/src/js/debug_mode_systray.js',
            'mgk_white_label/static/src/xml/debug_mode_systray.xml',
            'mgk_white_label/static/src/js/lang_switch_systray.js',
            'mgk_white_label/static/src/xml/lang_switch_systray.xml',
            'mgk_white_label/static/src/js/brand_preview.js',
            'mgk_white_label/static/src/xml/brand_preview.xml',
        ],
        'web.assets_tests': [
            'mgk_white_label/static/tests/tours/*.js',
        ],
    },
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': True,
}
