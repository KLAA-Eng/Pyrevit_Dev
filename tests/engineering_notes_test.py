# -*- coding: utf-8 -*-
import unittest

from lib.engineering_notes import (
    KIND_NOTE,
    KIND_SYMBOL,
    count_lines,
    is_engineer_note_type,
    is_engineer_symbol,
    new_kind_counts,
    normalize_name,
    report_lines,
    total_changed,
    total_count,
)


class NameMatchingTest(unittest.TestCase):
    def test_normalize_name_handles_case_space_and_apostrophes(self):
        self.assertEqual(u"KLAA - ENGINEER'S NOTE",
                         normalize_name(u"  klaa - Engineer’s Note "))
        self.assertEqual(u"", normalize_name(None))

    def test_note_type_matches_prefix_only(self):
        self.assertTrue(is_engineer_note_type(u"KLAA - ENGINEER'S NOTE 3/32\""))
        self.assertTrue(is_engineer_note_type(u"klaa - engineer‘s note"))
        self.assertFalse(is_engineer_note_type(u"KLAA - GENERAL NOTE"))
        self.assertFalse(is_engineer_note_type(None))
        self.assertFalse(is_engineer_note_type(u""))

    def test_symbol_matches_type_name_or_family_name(self):
        self.assertTrue(is_engineer_symbol(u"URL_KLAA_17GA", u"Other Family"))
        self.assertTrue(is_engineer_symbol(u"Type 1", u"URL_KLAA_17GA"))
        self.assertTrue(is_engineer_symbol(None, u" url_klaa_17ga "))
        self.assertTrue(is_engineer_symbol(u"Url_Klaa_17ga", None))

    def test_symbol_requires_exact_normalized_name(self):
        self.assertFalse(is_engineer_symbol(u"URL_KLAA_17GA2", u"URL_KLAA_17"))
        self.assertFalse(is_engineer_symbol(u"URL_KLAA_17GA - Copy", None))
        self.assertFalse(is_engineer_symbol(None, None))
        self.assertFalse(is_engineer_symbol(u"", u""))


class ReportingTest(unittest.TestCase):
    def test_totals_sum_both_kinds(self):
        counts = new_kind_counts()
        counts[KIND_NOTE]["view_changed"] = 3
        counts[KIND_NOTE]["sheet_changed"] = 1
        counts[KIND_SYMBOL]["view_changed"] = 2
        counts[KIND_SYMBOL]["already"] = 4
        self.assertEqual(6, total_changed(counts))
        self.assertEqual(4, total_count(counts, "already"))

    def test_report_without_symbols_is_notes_only(self):
        counts = new_kind_counts()
        counts[KIND_NOTE]["view_changed"] = 5
        lines = report_lines(counts, u"hidden", symbols_found=False)
        self.assertEqual(count_lines(counts[KIND_NOTE], u"hidden"), lines)
        self.assertEqual(u"**Changed in views:** 5", lines[0])
        self.assertEqual(u"**Already hidden:** 0", lines[2])
        self.assertFalse(any(line.startswith(u"##") for line in lines))

    def test_report_with_symbols_has_a_section_per_kind(self):
        counts = new_kind_counts()
        counts[KIND_NOTE]["view_changed"] = 5
        counts[KIND_SYMBOL]["sheet_changed"] = 2
        counts[KIND_SYMBOL]["failed"] = 1
        lines = report_lines(counts, u"unhidden", symbols_found=True)
        self.assertEqual(12, len(lines))
        self.assertEqual(u"## Engineer notes (text)", lines[0])
        self.assertEqual(u"**Changed in views:** 5", lines[1])
        self.assertEqual(u"## Engineer symbols (URL_KLAA_17GA)", lines[6])
        self.assertEqual(u"**Changed on sheets:** 2", lines[8])
        self.assertEqual(u"**Failed (state/write error):** 1", lines[11])


if __name__ == '__main__':
    unittest.main()
