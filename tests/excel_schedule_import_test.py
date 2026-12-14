from __future__ import print_function

import os
import sys
import unittest


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from lib.excel_schedule_import.grid import (
    cell_address,
    column_letter,
    default_sheet_name,
    excel_error_text,
    normalize_grid,
)
from lib.excel_schedule_import.mapping import (
    ROW_NUMBER_OPTION,
    STATUS_BLANK_HEADER,
    STATUS_DUPLICATE,
    STATUS_KEY_NAME,
    STATUS_MATCHED,
    STATUS_NOT_WRITABLE,
    STATUS_UNMATCHED,
    ScheduleFieldInfo,
    build_header_mapping,
    key_column_options,
    mapping_table_rows,
    problem_columns,
    unmatched_fields,
)
from lib.excel_schedule_import.plan import build_import_plan, removal_preview
from lib.excel_schedule_import.values import (
    KIND_INTEGER,
    KIND_MEASURE,
    KIND_NUMBER,
    KIND_TEXT,
    KIND_UNSUPPORTED,
    KIND_YESNO,
    STATUS_BLANK,
    STATUS_ERROR,
    STATUS_OK,
    cell_text,
    convert_cell,
)

NA_ERROR = -2146826246
DIV0_ERROR = -2146826281


def _template_fields():
    """Return fields shaped like the 'Excel to Revit' template schedule."""
    fields = [ScheduleFieldInfo('Key Name', 'Key Name', is_key_name=True)]
    for number in range(1, 4):
        name = 'C{}'.format(number)
        fields.append(ScheduleFieldInfo(name, name))
    return fields


def _converter(value, kind):
    return convert_cell(value, kind,
                        parse_measure=_fake_parse_measure,
                        to_internal=_inches_to_feet)


def _inches_to_feet(number):
    return number / 12.0


def _fake_parse_measure(text):
    if text.endswith('"'):
        try:
            return float(text[:-1]) / 12.0
        except ValueError:
            return None
    return None


class GridTests(unittest.TestCase):
    def test_column_letters_cover_multi_letter_columns(self):
        self.assertEqual(column_letter(1), 'A')
        self.assertEqual(column_letter(26), 'Z')
        self.assertEqual(column_letter(27), 'AA')
        self.assertEqual(column_letter(703), 'AAA')
        self.assertEqual(cell_address(4, 3), 'C4')
        with self.assertRaises(ValueError):
            column_letter(0)

    def test_normalize_grid_trims_trailing_blanks_and_pads_rows(self):
        grid = normalize_grid([
            ['C1', None, 'C3', None],
            ['a', '', 'c'],
            [None, '  ', None, None],
        ])
        self.assertEqual(grid, [['C1', None, 'C3'], ['a', '', 'c']])
        self.assertEqual(normalize_grid([[None, ' ']]), [])

    def test_default_sheet_prefers_remembered_then_template_then_first(self):
        names = ['Notes', 'excel to revit', 'Data']
        self.assertEqual(default_sheet_name(names, 'Data'), 'Data')
        self.assertEqual(default_sheet_name(names, 'Gone'), 'excel to revit')
        self.assertEqual(default_sheet_name(['A', 'B']), 'A')
        self.assertIsNone(default_sheet_name([]))

    def test_excel_error_values_are_recognized_but_bools_are_not(self):
        self.assertEqual(excel_error_text(NA_ERROR), '#N/A')
        self.assertIsNone(excel_error_text(True))
        self.assertIsNone(excel_error_text(3))
        self.assertIsNone(excel_error_text('#N/A'))


class HeaderMappingTests(unittest.TestCase):
    def test_template_headers_match_fields_case_and_space_insensitively(self):
        mapping = build_header_mapping(['c1', ' C2 ', 'C3'], _template_fields())
        self.assertEqual([column.status for column in mapping], [STATUS_MATCHED] * 3)
        self.assertEqual([column.field.name for column in mapping], ['C1', 'C2', 'C3'])

    def test_heading_match_used_when_name_differs(self):
        fields = [ScheduleFieldInfo('KLA_Wall_DL', 'Dead Load', KIND_MEASURE)]
        mapping = build_header_mapping(['dead  load'], fields)
        self.assertEqual(mapping[0].status, STATUS_MATCHED)
        self.assertEqual(mapping[0].field.name, 'KLA_Wall_DL')

    def test_ambiguous_heading_is_not_matched(self):
        fields = [ScheduleFieldInfo('A', 'Load'), ScheduleFieldInfo('B', 'Load')]
        mapping = build_header_mapping(['Load'], fields)
        self.assertEqual(mapping[0].status, STATUS_UNMATCHED)

    def test_unmatched_duplicate_blank_and_read_only_columns_are_reported(self):
        fields = _template_fields() + [
            ScheduleFieldInfo('Total', 'Total', KIND_NUMBER, writable=False,
                              reason='Calculated value field.')]
        headers = ['C1', 'Title', 'c1', None, 'Total']
        rows = [['x', 'y', 'z', 'has data', 1]]
        mapping = build_header_mapping(headers, fields, rows)
        statuses = [column.status for column in mapping]
        self.assertEqual(statuses, [
            STATUS_MATCHED, STATUS_UNMATCHED, STATUS_DUPLICATE,
            STATUS_BLANK_HEADER, STATUS_NOT_WRITABLE])
        self.assertIn('Column A', mapping[2].message)
        self.assertEqual(mapping[4].message, 'Calculated value field.')
        self.assertEqual(len(problem_columns(mapping)), 4)

    def test_blank_header_with_no_data_is_omitted(self):
        mapping = build_header_mapping(['C1', '', 'C2'], _template_fields(),
                                       [['a', None, 'b']])
        self.assertEqual([column.header for column in mapping], ['C1', 'C2'])

    def test_key_name_header_maps_even_without_key_field(self):
        mapping = build_header_mapping(['KEY NAME', 'C1'], _template_fields()[1:])
        self.assertEqual(mapping[0].status, STATUS_KEY_NAME)
        self.assertFalse(mapping[0].is_writable)

    def test_unmatched_fields_lists_fields_without_columns(self):
        fields = _template_fields()
        mapping = build_header_mapping(['C1'], fields)
        self.assertEqual([field.name for field in unmatched_fields(mapping, fields)],
                         ['C2', 'C3'])

    def test_key_options_default_to_key_name_then_row_number(self):
        fields = _template_fields() + [
            ScheduleFieldInfo('Flag', 'Flag', KIND_YESNO)]
        with_key = build_header_mapping(['C1', 'Key Name', 'Flag'], fields)
        options = key_column_options(with_key)
        self.assertEqual(options[0], ('Column B: Key Name', 1))
        self.assertEqual(options[1], (ROW_NUMBER_OPTION, None))
        self.assertEqual([index for _, index in options], [1, None, 0])
        without_key = key_column_options(build_header_mapping(['C1'], fields))
        self.assertEqual(without_key[0], (ROW_NUMBER_OPTION, None))

    def test_mapping_table_rows_offset_columns_and_label_types(self):
        fields = [ScheduleFieldInfo('Count', 'Count', KIND_INTEGER)]
        rows = mapping_table_rows(build_header_mapping(['Count', 'Extra'], fields), 3)
        self.assertEqual(rows[0][:5], ['C', 'Count', 'Matched', 'Count', 'Integer'])
        self.assertEqual(rows[1][:3], ['D', 'Extra', 'No matching field'])


class ValueConversionTests(unittest.TestCase):
    def assertConverted(self, value, kind, expected):
        result = _converter(value, kind)
        self.assertEqual(result.status, STATUS_OK, result.message)
        self.assertEqual(result.value, expected)

    def assertRejected(self, value, kind, fragment=''):
        result = _converter(value, kind)
        self.assertEqual(result.status, STATUS_ERROR)
        self.assertIn(fragment, result.message)

    def test_text_formats_numbers_like_excel_general(self):
        self.assertConverted(1.0, KIND_TEXT, '1')
        self.assertConverted(0.1 + 0.2, KIND_TEXT, '0.3')
        self.assertConverted('fmxfgmgm', KIND_TEXT, 'fmxfgmgm')
        self.assertConverted(None, KIND_TEXT, '')
        self.assertConverted(True, KIND_TEXT, 'Yes')
        self.assertEqual(cell_text(453423123.0), '453423123')

    def test_integer_accepts_whole_numbers_only(self):
        self.assertConverted(12.0, KIND_INTEGER, 12)
        self.assertConverted(' 7 ', KIND_INTEGER, 7)
        self.assertConverted('3.0', KIND_INTEGER, 3)
        self.assertRejected(2.5, KIND_INTEGER, 'whole number')
        self.assertRejected('abc', KIND_INTEGER, 'whole number')
        self.assertRejected(3e10, KIND_INTEGER, 'integer range')
        self.assertRejected('inf', KIND_INTEGER)

    def test_unitless_number(self):
        self.assertConverted(2.5, KIND_NUMBER, 2.5)
        self.assertConverted('-1.25', KIND_NUMBER, -1.25)
        self.assertRejected('1,5', KIND_NUMBER, 'not a number')
        self.assertRejected(True, KIND_NUMBER)

    def test_measure_uses_project_units_for_numbers_and_parser_for_text(self):
        self.assertConverted(18.0, KIND_MEASURE, 1.5)
        self.assertConverted('6', KIND_MEASURE, 0.5)
        self.assertConverted('12"', KIND_MEASURE, 1.0)
        self.assertRejected('twelve', KIND_MEASURE, 'project units')
        missing = convert_cell('12"', KIND_MEASURE)
        self.assertEqual(missing.status, STATUS_ERROR)

    def test_yes_no_words_and_numbers(self):
        for word in ('Yes', 'y', 'TRUE', '1', 'x'):
            self.assertConverted(word, KIND_YESNO, 1)
        for word in ('No', 'n', 'false', '0'):
            self.assertConverted(word, KIND_YESNO, 0)
        self.assertConverted(True, KIND_YESNO, 1)
        self.assertConverted(0.0, KIND_YESNO, 0)
        self.assertRejected(2.0, KIND_YESNO, 'Yes/No')
        self.assertRejected('maybe', KIND_YESNO, 'Yes/No')

    def test_blank_non_text_cells_are_skipped_not_errors(self):
        for kind in (KIND_INTEGER, KIND_NUMBER, KIND_MEASURE, KIND_YESNO):
            self.assertEqual(_converter('  ', kind).status, STATUS_BLANK)

    def test_excel_errors_and_unsupported_kinds_are_rejected(self):
        self.assertRejected(DIV0_ERROR, KIND_TEXT, '#DIV/0!')
        self.assertRejected(NA_ERROR, KIND_NUMBER, '#N/A')
        self.assertRejected('x', KIND_UNSUPPORTED, 'cannot be written')


class ImportPlanTests(unittest.TestCase):
    def _plan(self, headers, rows, existing, key_label=None, fields=None):
        mapping = build_header_mapping(headers, fields or _template_fields(), rows)
        key_index = None
        if key_label is not None:
            key_index = [column.header for column in mapping].index(key_label)
        return build_import_plan(rows, mapping, key_index, existing,
                                 lambda raw, field: _converter(raw, field.kind))

    def test_row_number_keys_update_existing_and_create_new(self):
        rows = [[1.0, 'a', 'b'], [2.0, 'c', 'd'], [3.0, 'e', 'f']]
        plan = self._plan(['C1', 'C2', 'C3'], rows, [('1', 101), ('2', 102)])
        self.assertEqual([(row.key, row.token) for row in plan.updates],
                         [('1', 101), ('2', 102)])
        self.assertEqual([row.key for row in plan.creates], ['3'])
        self.assertEqual([write.value for write in plan.creates[0].writes], ['3', 'e', 'f'])
        self.assertEqual(plan.creates[0].writes[1].address, 'B4')
        self.assertEqual(plan.missing, [])
        self.assertEqual(plan.write_count, 9)

    def test_key_name_column_matches_existing_and_lists_missing(self):
        rows = [['A', 'x'], [' B ', 'y'], ['D', 'z']]
        existing = [('A', 1), ('B', 2), ('C', 3)]
        plan = self._plan(['Key Name', 'C1'], rows, existing, 'Key Name')
        self.assertEqual([row.key for row in plan.updates], ['A', 'B'])
        self.assertEqual([row.key for row in plan.creates], ['D'])
        self.assertEqual(plan.missing, [('C', 3)])
        # The Key Name column sets the key, not a parameter write.
        self.assertEqual([write.field.name for write in plan.updates[0].writes], ['C1'])

    def test_blank_duplicate_and_error_keys_skip_rows(self):
        rows = [['A', '1'], [None, '2'], ['A', '3'], [NA_ERROR, '4'], [None, None]]
        plan = self._plan(['Key Name', 'C1'], rows, [], 'Key Name')
        self.assertEqual([row.key for row in plan.creates], ['A'])
        messages = [issue.message for issue in plan.row_issues]
        self.assertEqual(len(messages), 3)
        self.assertIn('blank', messages[0])
        self.assertEqual(plan.row_issues[0].address, 'A3')
        self.assertIn('duplicates row 2', messages[1])
        self.assertIn('#N/A', messages[2])
        self.assertEqual(plan.blank_rows, 1)

    def test_ambiguous_existing_keys_are_never_updated_or_removed(self):
        plan = self._plan(['Key Name', 'C1'], [['A', 'x']],
                          [('A', 1), ('A', 2), ('B', 3)], 'Key Name')
        self.assertEqual(plan.updates, [])
        self.assertEqual(plan.creates, [])
        self.assertIn('Several existing keys', plan.row_issues[0].message)
        self.assertEqual(plan.missing, [('B', 3)])

    def test_bad_cells_are_reported_and_other_cells_still_written(self):
        fields = [ScheduleFieldInfo('Key Name', is_key_name=True),
                  ScheduleFieldInfo('Qty', 'Qty', KIND_INTEGER),
                  ScheduleFieldInfo('Height', 'Height', KIND_MEASURE),
                  ScheduleFieldInfo('Done', 'Done', KIND_YESNO)]
        rows = [['K1', 'many', '24"', None]]
        plan = self._plan(['Key Name', 'Qty', 'Height', 'Done'], rows, [],
                          'Key Name', fields)
        writes = plan.creates[0].writes
        self.assertEqual([(write.field.name, write.value) for write in writes],
                         [('Height', 2.0)])
        self.assertEqual(plan.cell_issues[0].as_row()[:4], ['B2', 'K1', 'Qty', 'many'])
        self.assertEqual(plan.blank_cells, 1)

    def test_every_existing_key_is_a_removal_candidate_when_sheet_has_none(self):
        plan = self._plan(['C1'], [[None]], [('1', 9)])
        self.assertEqual(plan.creates + plan.updates, [])
        self.assertEqual(plan.missing, [('1', 9)])

    def test_removal_preview_lists_names_and_truncates(self):
        self.assertEqual(removal_preview(['A', '']), '- A\n- (blank Key Name)')
        text = removal_preview(['K{}'.format(i) for i in range(5)], limit=2)
        self.assertEqual(text.splitlines(), ['- K0', '- K1', '... and 3 more'])


if __name__ == '__main__':
    unittest.main()
