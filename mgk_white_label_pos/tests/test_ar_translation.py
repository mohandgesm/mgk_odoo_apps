# -*- coding: utf-8 -*-
"""Guard the completeness of the Arabic translation.

Every term Odoo can export for this module (field labels, help strings, view
terms, data-record names, python/_() strings) must be present in ``i18n/ar.po``
with a non-empty translation, and — for model/model_terms — with the exact
record reference, because since Odoo 16 model translations are applied per
referenced record: a translated msgid whose entry lacks the new record's ``#:``
reference silently renders in English for that record.
"""
import re
from collections import Counter

from odoo.modules.module import get_module_path
from odoo.tests import TransactionCase, tagged
from odoo.tools.translate import PoFileReader, TranslationModuleReader

MODULE = 'mgk_white_label_pos'


@tagged('post_install', '-at_install')
class TestArabicTranslation(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.exported = list(TranslationModuleReader(cls.env.cr, modules=[MODULE]))
        po_path = f'{get_module_path(MODULE)}/i18n/ar.po'
        with open(po_path, 'rb') as po_file:
            cls.po_rows = list(PoFileReader(po_file))

    @staticmethod
    def _placeholders(text):
        """Return the named placeholders and the count of positional ones."""
        named = Counter(re.findall(r'%\((\w+)\)[sdif]', text))
        positional = re.sub(r'%\(\w+\)[sdif]', '', text).replace('%%', '')
        return named, len(re.findall(r'%[sdif]', positional))

    def test_every_term_is_translated(self):
        """Every exportable source string has a non-empty Arabic translation."""
        translated = {row['src'] for row in self.po_rows if row['value']}
        missing = sorted({source for (__, ttype, name, res_id, source, value, comments)
                          in self.exported if source not in translated})
        self.assertFalse(missing, (
            'Untranslated terms in i18n/ar.po — add an Arabic msgstr for:\n'
            + '\n'.join(f'  - {term[:100]!r}' for term in missing)))

    def test_model_terms_carry_their_record_references(self):
        """Every model/model_terms occurrence of the export is referenced in the
        po entry of its msgid — otherwise the (translated) msgid still shows in
        English on the unreferenced record."""
        covered = {
            (row['type'], row['name'], f"{row['module']}.{row['imd_name']}", row['src'])
            for row in self.po_rows if row['type'] in ('model', 'model_terms')}
        missing = sorted(
            f'{ttype}:{name}:{res_id}  (msgid: {source[:60]!r})'
            for (__, ttype, name, res_id, source, value, comments) in self.exported
            if ttype in ('model', 'model_terms')
            and (ttype, name, res_id, source) not in covered)
        self.assertFalse(missing, (
            'i18n/ar.po entries are missing record references — regenerate the '
            'references (export the POT and merge) for:\n'
            + '\n'.join(f'  - {line}' for line in missing)))

    def test_no_stale_entries(self):
        """Every po entry still corresponds to an exportable term, so the file
        does not accumulate dead translations."""
        exported_sources = {source for (__, ttype, name, res_id, source, value, comments)
                            in self.exported}
        stale = sorted({row['src'] for row in self.po_rows
                        if row['src'] not in exported_sources})
        self.assertFalse(stale, (
            'Stale entries in i18n/ar.po (term no longer exists in the module):\n'
            + '\n'.join(f'  - {term[:100]!r}' for term in stale)))

    def test_placeholders_match(self):
        """The Arabic text keeps exactly the source's format placeholders, so
        translated strings never crash at formatting time."""
        bad = sorted({
            f'{row["src"][:70]!r} => {row["value"][:70]!r}'
            for row in self.po_rows if row['value']
            and self._placeholders(row['src']) != self._placeholders(row['value'])})
        self.assertFalse(bad, (
            'Placeholder mismatch between msgid and msgstr in i18n/ar.po:\n'
            + '\n'.join(f'  - {line}' for line in bad)))
