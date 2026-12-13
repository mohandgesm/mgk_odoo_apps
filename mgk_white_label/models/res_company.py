# -*- coding: utf-8 -*-
"""The brand each company shows in place of "Odoo".

Everything lives on the company, so a multi-company database can show one
brand per company: the login page and the portal follow the company the
request runs under (the website's company when Website is installed), and an
e-mail follows the company of the record it was sent from.
"""

import re
import unicodedata

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

#: The animations a brand can play. ``none`` is the static default.
BRAND_ANIMATIONS = [
    ('none', 'Static'),
    ('fade', 'Fade In'),
    ('shimmer', 'Shimmer'),
    ('glow', 'Glow'),
    ('typewriter', 'Typewriter'),
    ('wave', 'Wave'),
    ('gradient', 'Gradient Flow'),
]

_COLOR_RE = re.compile(r'^#[0-9a-fA-F]{6}$')
_URL_RE = re.compile(r'^https?://\S+$', re.IGNORECASE)
#: Text the wave may not split letter by letter: joining scripts (Arabic,
#: Syriac...) lose their joined forms, and combining marks (accents, Indic and
#: Thai vowel signs), zero-width joiners, variation selectors and emoji come
#: apart from their base character. Such a brand moves word by word instead.
_NO_LETTER_SPLIT_RE = re.compile(
    '[\u0300-\u036F\u0483-\u0489\u0591-\u05C7\u0600-\u08FF\u0900-\u0DFF'
    '\u0E00-\u0FFF\u1000-\u109F\u1AB0-\u1AFF\u1DC0-\u1DFF\u200C\u200D'
    '\u20D0-\u20FF\uFB50-\uFDFF\uFE00-\uFE0F\uFE20-\uFE2F\uFE70-\uFEFF'
    '\U00010000-\U0010FFFF]')


class ResCompany(models.Model):
    _inherit = 'res.company'

    wl_brand_name = fields.Char(
        string="Brand Name", translate=True,
        help="Shown as \"Powered by <brand>\" in place of Odoo. Leave empty to "
             "use the company name.")
    wl_brand_url = fields.Char(
        string="Brand Link",
        help="Where the brand links to. Leave empty for plain text without a link.")
    wl_brand_color = fields.Char(
        string="Brand Colour",
        help="Colour of the brand text. Leave empty to follow the surrounding text.")
    wl_brand_animation = fields.Selection(
        BRAND_ANIMATIONS, string="Brand Animation", default='none', required=True)
    wl_favicon = fields.Binary(
        string="Brand Favicon", attachment=True,
        help="Icon shown in the browser tab. Leave empty to keep the default icon.")
    wl_brand_label = fields.Char(
        string="Displayed Brand", compute='_compute_wl_brand_label',
        help="The brand name, or the company name when no brand name is set.")

    @api.depends('wl_brand_name', 'name')
    @api.depends_context('lang')  # the brand name is translatable
    def _compute_wl_brand_label(self):
        for company in self:
            company.wl_brand_label = (company.wl_brand_name or '').strip() or company.name or ''

    @api.constrains('wl_brand_url')
    def _check_wl_brand_url(self):
        for company in self:
            url = (company.wl_brand_url or '').strip()
            if url and not _URL_RE.match(url):
                raise ValidationError(_(
                    "The brand link of %s must start with http:// or https://.",
                    company.display_name))

    @api.constrains('wl_brand_color')
    def _check_wl_brand_color(self):
        for company in self:
            color = company.wl_brand_color
            if color and not _COLOR_RE.match(color):
                raise ValidationError(_(
                    "The brand colour of %s must be a hex colour such as #1A73E8.",
                    company.display_name))

    def _wl_brand(self):
        """Return what the templates need to draw the brand of this company.

        ``style`` carries only values the constraints above have validated, so
        it is safe to put in a ``style`` attribute.
        """
        self.ensure_one()
        company = self.sudo()
        label = company.wl_brand_label
        style = ['--wl-len: %d' % max(len(label), 1)]
        if company.wl_brand_color:
            # The plain `color` too: website footers colour their links with a
            # more specific rule than any stylesheet of ours, an inline style wins.
            style.append('--wl-color: %s; color: %s' % (company.wl_brand_color, company.wl_brand_color))
        if _NO_LETTER_SPLIT_RE.search(label) or any(unicodedata.combining(char) for char in label):
            chunks = [chunk for chunk in re.split(r'(\s+)', label) if chunk]
        else:
            chunks = list(label)
        return {
            'label': label,
            'chunks': chunks,
            'url': (company.wl_brand_url or '').strip() or False,
            'color': company.wl_brand_color or False,
            'animation': company.wl_brand_animation or 'none',
            'style': '; '.join(style),
        }

    def _wl_head(self):
        """Return the browser tab title and favicon for this company."""
        self.ensure_one()
        # bin_size: only learn whether there is an icon, never load its bytes.
        company = self.sudo().with_context(bin_size=True)
        params = self.env['ir.config_parameter'].sudo()
        head = {'title': False, 'favicon': False}
        if params.get_param('mgk_white_label.browser_title'):
            head['title'] = company.wl_brand_label
        if company.wl_favicon:
            # The write date busts the browser cache when the icon changes.
            head['favicon'] = '/mgk_white_label/favicon/%d?unique=%s' % (
                company.id, fields.Datetime.to_string(company.write_date).replace(' ', 'T'))
        return head
