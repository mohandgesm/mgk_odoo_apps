# -*- coding: utf-8 -*-
{
    'name': 'White Label Branding: Point of Sale',
    'version': '18.0.1.0.0',
    'category': 'Extra Tools',
    'summary': 'Your brand instead of "Powered by Odoo" on POS receipts and the customer display',
    'description': """
White Label Branding: Point of Sale
===================================
Bridge between White Label Branding and the Point of Sale, installed on its
own when both are present.

* The printed receipt says "Powered by <your brand>" instead of "Powered by Odoo".
* The customer display shows the brand instead of the Odoo logo.
* The POS browser tab is named after the brand and shows the company favicon.
* The brand is the one of the company that owns the POS, so every company of a
  multi-company database prints its own.
""",
    'author': 'Mohand GK',
    'support': 'mohandgesm8420@gmail.com',
    'license': 'OPL-1',
    'depends': ['mgk_white_label', 'point_of_sale'],
    'data': [
        'views/pos_index_templates.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'mgk_white_label_pos/static/src/app/**/*',
        ],
        'point_of_sale.customer_display_assets': [
            'mgk_white_label_pos/static/src/customer_display/**/*',
        ],
    },
    'images': ['static/description/banner.png'],
    'installable': True,
    'auto_install': True,
    'application': False,
}
