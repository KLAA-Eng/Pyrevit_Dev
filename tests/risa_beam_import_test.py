from __future__ import print_function, unicode_literals

import os
import sys
import unittest


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from lib.risa_beam_import.highlight import (
    DEFAULT_CATEGORY_COLORS,
    color_for,
    default_color_hex,
    hex_to_rgb,
    is_tool_region,
    parse_category,
    rectangle_corners,
    region_comment,
    rgb_to_hex,
    validate_settings,
)
from lib.risa_beam_import.matching import match_beams, resolve_type_names
from lib.risa_beam_import.rows import (
    anchor_grid,
    format_camber,
    format_number,
    format_studs,
    header_warnings,
    normalize_mark,
    parameter_values,
    parse_detail_rows,
)


# Shaped like the sample "Detail Export" sheet: a control row, a header row,
# then data with Excel Value2 types (floats, text and None).
SAMPLE_GRID = [
    ['0;', 'Opt2', '0'],
    ['beam tag', 'shape', 'studs', 'camber', 'left rxn', 'right rxn',
     'left tors rxn', 'right tors rxn', 'dc-flag'],
    ['7B1', 'A12x108', 0.0, 1.5, 69.0, 69.0, 10.199999999999999,
     10.199999999999999, None],
    ['7B11', 'A8x72', 0.0, 0.0, 19.0, 19.0, 2.9, 2.9, 'DC6'],
    [None, None, None, None, None, None, None, None, None],
    [None, 'A8x52', 0.0, 0.0, 5.0, 5.0, 1.0, 1.0, None],
    ['B1 (4)', 'a8x52', 12.0, 0.75, 'x', None, 1.0, 1.0, 'null'],
]


class RowParsingTests(unittest.TestCase):
    def test_skips_header_rows_and_reads_fixed_columns(self):
        rows, blank_rows = parse_detail_rows(SAMPLE_GRID, 2)

        self.assertEqual(['7B1', '7B11', 'B1'], [row.mark for row in rows])
        first = rows[0]
        self.assertEqual(3, first.row_number)
        self.assertEqual('A12x108', first.shape)
        self.assertEqual(1.5, first.camber)
        self.assertEqual(69.0, first.right_rxn)
        self.assertEqual('', first.dc_flag)
        self.assertEqual('DC6', rows[1].dc_flag)
        # Fully blank rows are ignored; data rows without a mark are reported.
        self.assertEqual([6], blank_rows)

    def test_bad_numbers_become_blank_with_an_issue_and_null_is_blank(self):
        rows, _ = parse_detail_rows(SAMPLE_GRID, 2)
        last = rows[2]

        self.assertIsNone(last.left_rxn)
        self.assertEqual(1, len(last.issues))
        self.assertIn('left_rxn', last.issues[0])
        self.assertIsNone(last.right_rxn)
        self.assertEqual('', last.dc_flag)

    def test_short_rows_without_dc_column_parse(self):
        rows, _ = parse_detail_rows([['h'], ['B3', 'A8x52', 0, 0, 18, 2.9]], 1)

        self.assertEqual('B3', rows[0].mark)
        self.assertIsNone(rows[0].right_tors)
        self.assertEqual('', rows[0].dc_flag)

    def test_header_warning_flags_wrong_header_row(self):
        self.assertEqual([], header_warnings(SAMPLE_GRID, 2))
        warnings = header_warnings(SAMPLE_GRID, 1)
        self.assertTrue(warnings)
        self.assertIn('column A', warnings[0])
        self.assertEqual([], header_warnings(SAMPLE_GRID, 0))

    def test_marks_use_first_token_and_whole_number_floats(self):
        self.assertEqual('B1', normalize_mark('B1 (4)'))
        self.assertEqual('12', normalize_mark(12.0))
        self.assertEqual('', normalize_mark('   '))
        self.assertEqual('', normalize_mark(None))

    def test_anchor_grid_restores_a1_offsets(self):
        grid = anchor_grid([['a', 'b']], 3, 2)

        self.assertEqual([[], [], [None, 'a', 'b']], grid)


class FormattingTests(unittest.TestCase):
    def test_camber_uses_quarter_fractions_like_the_graph(self):
        self.assertEqual(('1 1/2', False), format_camber(1.5))
        self.assertEqual(('3/4', False), format_camber(0.75))
        self.assertEqual(('2', False), format_camber(2.0))
        self.assertEqual(('10 1/4', False), format_camber(10.25))
        self.assertEqual(('', False), format_camber(0.0))
        self.assertEqual(('', False), format_camber(None))

    def test_camber_off_quarter_values_round_and_flag(self):
        self.assertEqual(('1/2', True), format_camber(0.6))

    def test_studs_and_numbers(self):
        self.assertEqual('', format_studs(0.0))
        self.assertEqual('', format_studs(None))
        self.assertEqual('12', format_studs(12.0))
        self.assertEqual('10.2', format_number(10.199999999999999))
        self.assertEqual('69', format_number(69.0))
        self.assertEqual('', format_number(None))

    def test_parameter_values_follow_graph_targets(self):
        rows, _ = parse_detail_rows(SAMPLE_GRID, 2)
        values = dict((item['parameter'], item) for item in parameter_values(rows[0]))

        self.assertEqual('1 1/2', values['Camber Size']['text'])
        self.assertEqual(1.5, values['Camber Size']['number'])
        self.assertEqual('', values['Number of studs']['text'])
        self.assertEqual(69.0, values['Start Reaction - Total']['number'])
        self.assertEqual(10.199999999999999, values['Axial End Reaction']['number'])
        self.assertEqual('', values['Comments']['text'])
        self.assertEqual(7, len(values))


class MatchingTests(unittest.TestCase):
    def setUp(self):
        grid = [['h'], ['B1', 'A8x52'], ['B2', 'A8x72'], ['B1', 'A10x88'],
                ['B9', 'A99x1']]
        self.rows, _ = parse_detail_rows(grid, 1)

    def test_matches_by_mark_and_reports_unmatched_both_ways(self):
        result = match_beams(
            [(10, 'B1'), (11, 'B1 north'), (12, 'B7'), (13, '')],
            self.rows, other_beams=[(20, 'B2')])

        self.assertEqual([(10, 2), (11, 2)],
                         [(beam_id, row.row_number) for beam_id, row in result.matches])
        self.assertEqual([(12, 'B7', 'Mark not found in spreadsheet'),
                          (13, '', 'Mark is blank')], result.unmatched_beams)
        self.assertEqual(
            [('B2', 'Mark found only on framing of another family'),
             ('B9', 'No beam with this mark')],
            [(row.mark, reason) for row, reason in result.unmatched_rows])
        self.assertEqual([4], [row.row_number for row in result.duplicate_rows])

    def test_type_resolution_is_exact_then_case_insensitive(self):
        mapping, missing = resolve_type_names(self.rows, ['A8X52', 'A8x72'])

        self.assertEqual('A8X52', mapping['A8x52'])
        self.assertEqual('A8x72', mapping['A8x72'])
        self.assertEqual(['A10x88', 'A99x1'], missing)


class CategoryColorTests(unittest.TestCase):
    def test_defaults_match_the_graph_inputs(self):
        self.assertEqual(('DC1', (255, 150, 250)), DEFAULT_CATEGORY_COLORS[0])
        self.assertEqual(('DC6', (0, 154, 204)), DEFAULT_CATEGORY_COLORS[5])
        self.assertEqual('#F69B3B', default_color_hex()['DC2'])

    def test_category_parsing(self):
        self.assertEqual('DC3', parse_category('DC3'))
        self.assertEqual('DC5', parse_category('see dc-05 note'))
        self.assertIsNone(parse_category('steel'))
        self.assertIsNone(parse_category(None))

    def test_color_for_uses_mapping_and_reports_unknown(self):
        mapping = dict(DEFAULT_CATEGORY_COLORS)

        self.assertEqual(('DC4', (172, 253, 172)), color_for('DC4', mapping))
        self.assertEqual(('DC7', None), color_for('DC7', mapping))
        self.assertEqual((None, None), color_for('', mapping))

    def test_hex_round_trip(self):
        self.assertEqual((0, 154, 204), hex_to_rgb('#009ACC'))
        self.assertEqual((0, 154, 204), hex_to_rgb('009acc'))
        self.assertIsNone(hex_to_rgb('#12345'))
        self.assertEqual('#009ACC', rgb_to_hex((0, 154, 204)))


class HighlightAndSettingsTests(unittest.TestCase):
    def test_region_marker_round_trip(self):
        comment = region_comment('DC3', '7B12')

        self.assertEqual('KLA-RISA-DC DC3 7B12', comment)
        self.assertTrue(is_tool_region(comment))
        self.assertFalse(is_tool_region('DC3'))
        self.assertFalse(is_tool_region(None))

    def test_rectangle_corners_and_degenerate_boxes(self):
        self.assertEqual([(-1.0, -1.0), (3.0, -1.0), (3.0, 2.0), (-1.0, 2.0)],
                         rectangle_corners((0.0, 0.0), (2.0, 1.0), padding=1.0))
        self.assertIsNone(rectangle_corners((1.0, 1.0), (1.0, 4.0)))

    def _settings(self, **overrides):
        settings = {
            'excel_path': 'C:/data/risa.xlsx', 'sheet_name': 'Detail Export',
            'header_rows': '2', 'framing_family': 'A-Shape_KLAA_22SE',
            'tag_family': 'Structural_Framing_KLAA_24Tag',
            'region_type': 'Solid Grey 168 (transparent)', 'view_ids': [1],
            'colors': default_color_hex(),
        }
        settings.update(overrides)
        return settings

    def test_valid_settings_return_parsed_values(self):
        errors, header_rows, colors = validate_settings(
            self._settings(), lambda path: True)

        self.assertEqual([], errors)
        self.assertEqual(2, header_rows)
        self.assertEqual((255, 150, 250), colors['DC1'])

    def test_invalid_settings_list_every_problem(self):
        colors = default_color_hex()
        colors['DC2'] = 'orange'
        errors, header_rows, _ = validate_settings(
            self._settings(excel_path='C:/data/risa.csv', header_rows='-1',
                           tag_family='', colors=colors),
            lambda path: True)

        self.assertIsNone(header_rows)
        self.assertEqual(4, len(errors))
        self.assertIn('DC2', errors[-1])

    def test_missing_file_and_no_views_skip_highlight_requirements(self):
        errors, _, _ = validate_settings(
            self._settings(view_ids=[], tag_family='', region_type=''),
            lambda path: False)

        self.assertEqual(1, len(errors))
        self.assertIn('not found', errors[0])


if __name__ == '__main__':
    unittest.main()
