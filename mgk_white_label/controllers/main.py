# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request


class WhiteLabelController(http.Controller):

    @http.route('/mgk_white_label/favicon/<int:company_id>', type='http', auth='public',
                methods=['GET'], readonly=True)
    def favicon(self, company_id, unique=None, **kwargs):
        """Serve a company's favicon to anyone, signed in or not.

        The login page shows it before anybody has signed in, so this cannot
        go through /web/image and the visitor's access rights. ``sudo`` is
        confined to this one field, which is public by nature: it is what every
        visitor's browser tab displays. A company without a favicon, or an id
        that does not exist, gets Odoo's default icon.
        """
        company = request.env['res.company'].sudo().browse(company_id).exists()
        if not company or not company.with_context(bin_size=True).wl_favicon:
            return request.redirect('/web/static/img/favicon.ico')
        stream = request.env['ir.binary']._get_image_stream_from(
            company, 'wl_favicon', default_mimetype='image/x-icon')
        # The URL carries ?unique=<write date>, so it can be cached for good.
        return stream.get_response(immutable=bool(unique))
