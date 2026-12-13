# -*- coding: utf-8 -*-
"""Brand the "Powered by Odoo" link of outgoing e-mails.

The link is not in one place: the two notification layouts of ``mail``, the
sign-up and portal invitations and many module mail templates each carry their
own copy. Rewriting the finished body as it leaves is the one point all of them
go through, including templates a buyer has customised or installed later.

Only the footer link is touched: an ``<a>`` to odoo.com carrying core's
``utm_source=db`` tag, whose whole text is "Odoo". A link to odoo.com that a
user wrote in a message has no such tag and stays as written. The "Powered by"
text before the link stays as rendered, in whatever language the e-mail is.
"""

import re

from markupsafe import escape

from odoo import models

from .res_config_settings import PARAM_MAIL_FOOTER

_ODOO_LINK_RE = re.compile(
    r'<a\b(?P<attrs>[^>]*\bhref=(?P<q>["\'])https?://(?:www\.)?odoo\.com[/?][^"\']*utm_source=db[^"\']*(?P=q)[^>]*)>'
    r'\s*Odoo\s*</a>',
    re.IGNORECASE)
_STYLE_RE = re.compile(r'\bstyle=(["\'])(?P<style>.*?)\1', re.IGNORECASE | re.DOTALL)


class MailMail(models.Model):
    _inherit = 'mail.mail'

    def _prepare_outgoing_body(self):
        body = super()._prepare_outgoing_body()
        if not body or 'odoo.com' not in body:
            return body
        if not self.env['ir.config_parameter'].sudo().get_param(PARAM_MAIL_FOOTER):
            return body
        company = self.record_company_id or self.author_id.company_id or self.env.company
        return self._wl_brand_body(body, company)

    def _wl_brand_body(self, body, company):
        """Return ``body`` with every "Odoo" link replaced by ``company``'s brand."""
        brand = company._wl_brand()

        def _replace(match):
            # Keep the e-mail's own styling (font, the layout's secondary
            # colour) unless the brand has a colour of its own.
            style_match = _STYLE_RE.search(match.group('attrs'))
            style = style_match.group('style') if style_match else ''
            if brand['color']:
                style = 'color: %s;' % brand['color']
            style_attr = ' style="%s"' % escape(style) if style else ''
            label = escape(brand['label'])
            if not brand['url']:
                return '<span%s>%s</span>' % (style_attr, label)
            return '<a target="_blank" href="%s"%s>%s</a>' % (
                escape(brand['url']), style_attr, label)

        return _ODOO_LINK_RE.sub(_replace, body)
