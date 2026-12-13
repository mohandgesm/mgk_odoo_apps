# -*- coding: utf-8 -*-
"""The brand of a company: its fallbacks, its validation, and how it replaces
the Odoo link of outgoing e-mails."""

from odoo.exceptions import ValidationError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase

from ..models.res_config_settings import PARAM_MAIL_FOOTER

#: The footer link as mail's notification layout renders it.
LAYOUT_LINK = ('Powered by <a target="_blank" href="https://www.odoo.com?utm_source=db&amp;'
               'utm_medium=email" style="color: #875A7B;">Odoo</a>')


@tagged('post_install', '-at_install')
class TestBrand(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.company.write({
            'name': 'Acme Holding',
            'wl_brand_name': False,
            'wl_brand_url': False,
            'wl_brand_color': False,
            'wl_brand_animation': 'none',
        })
        cls.env['ir.config_parameter'].sudo().set_param(PARAM_MAIL_FOOTER, 'True')

    # -- label and fallbacks -------------------------------------------

    def test_label_falls_back_to_the_company_name(self):
        self.assertEqual(self.company.wl_brand_label, 'Acme Holding')
        self.company.wl_brand_name = '   '
        self.assertEqual(self.company.wl_brand_label, 'Acme Holding',
                         "a name of blanks is no name")

    def test_label_uses_the_brand_name(self):
        self.company.wl_brand_name = 'Acme Cloud'
        self.assertEqual(self.company._wl_brand()['label'], 'Acme Cloud')

    def test_label_follows_the_language(self):
        self.env['res.lang']._activate_lang('ar_001')
        self.company.with_context(lang='en_US').wl_brand_name = 'Acme Cloud'
        self.company.with_context(lang='ar_001').wl_brand_name = 'أكمي كلاود'
        self.assertEqual(self.company.with_context(lang='en_US').wl_brand_label, 'Acme Cloud')
        self.assertEqual(self.company.with_context(lang='ar_001').wl_brand_label, 'أكمي كلاود')

    def test_brand_without_url_has_no_link(self):
        self.assertFalse(self.company._wl_brand()['url'])

    def test_style_carries_the_colour_only_when_set(self):
        self.assertNotIn('--wl-color', self.company._wl_brand()['style'])
        self.company.wl_brand_color = '#1A73E8'
        self.assertIn('--wl-color: #1A73E8', self.company._wl_brand()['style'])

    def test_wave_splits_latin_into_letters(self):
        self.company.wl_brand_name = 'Ab c'
        self.assertEqual(self.company._wl_brand()['chunks'], ['A', 'b', ' ', 'c'])

    def test_wave_keeps_arabic_words_whole(self):
        """Arabic letters join: one span per letter would break every word."""
        self.company.wl_brand_name = 'شركة النور'
        self.assertEqual(self.company._wl_brand()['chunks'], ['شركة', ' ', 'النور'])

    def test_wave_keeps_combining_marks_with_their_letter(self):
        """A decomposed accent, an Indic vowel sign or an emoji sequence would
        come apart from its base character in a span of its own."""
        for label in ('Cafe\u0301 Bar', 'हिन्दी ब्रांड', 'Acme \U0001F680'):
            self.company.wl_brand_name = label
            self.assertEqual(''.join(self.company._wl_brand()['chunks']), label)
            self.assertEqual(self.company._wl_brand()['chunks'], label.split(' ')[:1] + [' '] + label.split(' ')[1:])

    # -- validation ----------------------------------------------------

    def test_url_must_be_http(self):
        for url in ('javascript:alert(1)', 'example.com', 'ftp://example.com'):
            with self.assertRaises(ValidationError, msg=url):
                self.company.wl_brand_url = url
                self.company.flush_recordset(['wl_brand_url'])
        self.company.wl_brand_url = 'https://example.com/about'

    def test_colour_must_be_hex(self):
        """The colour lands in a style attribute: nothing else may get there."""
        for color in ('red', '#12345', '#1234567', 'red; background: url(x)'):
            with self.assertRaises(ValidationError, msg=color):
                self.company.wl_brand_color = color
                self.company.flush_recordset(['wl_brand_color'])
        self.company.wl_brand_color = '#00aa00'

    # -- e-mails -------------------------------------------------------

    def _mail(self, body):
        return self.env['mail.mail'].create({
            'body_html': body,
            'email_to': 'someone@example.com',
            'subject': 'Test',
        })

    def test_mail_footer_shows_the_brand(self):
        self.company.write({'wl_brand_name': 'Acme Cloud', 'wl_brand_url': 'https://acme.example'})
        body = self._mail('<p>Hello</p><div>%s</div>' % LAYOUT_LINK)._prepare_outgoing_body()
        self.assertNotIn('odoo.com', body)
        self.assertIn('Powered by <a target="_blank" href="https://acme.example" '
                      'style="color: #875A7B;">Acme Cloud</a>', body)

    def test_mail_footer_keeps_the_translated_prefix(self):
        """Only the link is replaced: the words before it stay in the e-mail's language."""
        arabic = LAYOUT_LINK.replace('Powered by', 'مشغل بواسطة')
        body = self._mail('<div>%s</div>' % arabic)._prepare_outgoing_body()
        self.assertIn('مشغل بواسطة <span style="color: #875A7B;">Acme Holding</span>', body)

    def test_mail_footer_brand_colour_wins(self):
        self.company.wl_brand_color = '#112233'
        body = self._mail('<div>%s</div>' % LAYOUT_LINK)._prepare_outgoing_body()
        self.assertIn('<span style="color: #112233;">Acme Holding</span>', body)

    def test_mail_footer_escapes_the_brand(self):
        self.company.wl_brand_name = '<b>Acme</b>'
        body = self._mail('<div>%s</div>' % LAYOUT_LINK)._prepare_outgoing_body()
        self.assertIn('&lt;b&gt;Acme&lt;/b&gt;', body)
        self.assertNotIn('<b>Acme</b>', body)

    def test_mail_other_odoo_links_are_left_alone(self):
        """A link to odoo.com whose text is not just "Odoo" is the sender's own content."""
        link = '<a href="https://www.odoo.com/app/website">Create a free website</a>'
        body = self._mail('<div>%s %s</div>' % (link, LAYOUT_LINK))._prepare_outgoing_body()
        self.assertIn(link, body)

    def test_mail_user_written_odoo_link_is_left_alone(self):
        """Only the footer link carries utm_source=db: a user's own link stays."""
        link = '<a href="https://www.odoo.com/">Odoo</a>'
        body = self._mail('<p>We implement %s.</p><div>%s</div>' % (link, LAYOUT_LINK))._prepare_outgoing_body()
        self.assertIn(link, body)
        self.assertNotIn('utm_source=db', body)

    def test_mail_footer_switch_off_keeps_odoo(self):
        self.env['ir.config_parameter'].sudo().set_param(PARAM_MAIL_FOOTER, False)
        body = self._mail('<div>%s</div>' % LAYOUT_LINK)._prepare_outgoing_body()
        self.assertIn('>Odoo</a>', body)

    def test_mail_follows_the_record_company(self):
        other = self.env['res.company'].create({'name': 'Second Co', 'wl_brand_name': 'Second Brand'})
        mail = self._mail('<div>%s</div>' % LAYOUT_LINK)
        mail.record_company_id = other
        self.assertIn('Second Brand', mail._prepare_outgoing_body())
