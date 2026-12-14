from __future__ import print_function

import os
import sys
import unittest


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from lib.drilled_pier_tagging.ordering import (
    DEFAULT_TOLERANCE_FT,
    SOURCE_ETABS,
    SOURCE_RAM,
    Pier,
    find_ambiguities,
    match_rows,
    order_piers,
    parse_tolerance,
    quantize,
)
from lib.drilled_pier_tagging.workbook import (
    SHEET_NAME,
    WorkbookLayoutError,
    column_letter,
    detect_layout,
    find_sheet_name,
    parse_rows,
    to_number,
)


NA = -2146826246  # Excel COM Value2 for #N/A

# Header layout of the KL&A "Drilled Pier Import" test workbook (A-F).
HEADED_GRID = [
    ['dp_Analysis Map', 'RAM SS Column Number', 'dp_Compression Load',
     'dp_Tension Load', 'dp_Shear Load', 'Pier Type'],
    [1.0, 1.0, 15000.0, 0.0, 1.167, 'P3 (42")'],
    [2.0, 2.0, 169.4, 0.0, 4.79, 'P3 (42")'],
    [3.0, 3.0, -6.299, -9.166, 1.381, 'P3 (42")'],
]

# Header-less layout read by the Dynamo graph: loads in C, E and G.
LEGACY_GRID = [
    ['Map', 'Column', 'Load A', 'Cap', 'Load B', 'Cap', 'Load C'],
    [None, None, 120.0, 540.0, 0.0, 106.0, 4.5],
    [None, None, 95.5, 540.0, -3.25, 106.0, 2.0],
    [None, None, None, None, None, None, None],
    [None, None, 10.0, 540.0, 0.0, 106.0, 1.0],
]


class WorkbookParsingTests(unittest.TestCase):
    def test_headed_layout_reads_named_columns_and_analysis_map_keys(self):
        parsed = parse_rows(HEADED_GRID)

        self.assertEqual(parsed.layout.source, 'headers')
        self.assertEqual(parsed.layout.key_column, 0)
        self.assertEqual([row.key for row in parsed.rows], [1, 2, 3])
        third = parsed.rows[2]
        self.assertEqual((third.compression, third.tension, third.shear),
                         (-6.299, -9.166, 1.381))
        self.assertEqual(third.sheet_row, 4)
        self.assertEqual(parsed.problems, [])

    def test_legacy_layout_uses_dynamo_columns_and_row_position(self):
        parsed = parse_rows(LEGACY_GRID)

        self.assertEqual(parsed.layout.source, 'legacy')
        self.assertEqual(parsed.layout.load_columns,
                         {'compression': 2, 'tension': 4, 'shear': 6})
        self.assertTrue(parsed.layout.warnings)
        # Sheet row 2 is pier 1; a blank row still consumes its position.
        self.assertEqual([(row.sheet_row, row.key) for row in parsed.rows],
                         [(2, 1), (3, 2), (5, 4)])
        self.assertEqual(parsed.rows[1].tension, -3.25)
        self.assertEqual(parsed.blank_row_count, 1)

    def test_partial_load_headers_are_refused(self):
        with self.assertRaises(WorkbookLayoutError):
            detect_layout(['dp_Analysis Map', 'dp_Compression Load', 'dp_Shear Load'])

    def test_duplicate_load_header_is_refused(self):
        with self.assertRaises(WorkbookLayoutError):
            detect_layout(['dp_Compression Load', 'dp_Tension Load',
                           'dp_Shear Load', ' DP_shear  load '])

    def test_headers_match_ignoring_case_and_spacing(self):
        layout = detect_layout([' DP_Analysis  Map', 'dp_compression load',
                                'DP_TENSION LOAD', 'dp_Shear Load '])
        self.assertEqual(layout.source, 'headers')
        self.assertEqual(layout.load_columns['tension'], 2)

    def test_excel_error_and_text_cells_are_reported_not_written(self):
        grid = [HEADED_GRID[0],
                [1.0, 1.0, NA, 0.0, 2.0, ''],
                [2.0, 2.0, NA, 'abc', NA, ''],
                [3.0, 3.0, '1,250.5', None, 3.0, '']]
        parsed = parse_rows(grid)

        first = parsed.rows[0]
        self.assertIsNone(first.compression)
        self.assertEqual(first.tension, 0.0)
        self.assertIn('#N/A', first.warnings[0])
        self.assertEqual([problem.sheet_row for problem in parsed.problems], [3])
        third = parsed.rows[1]
        self.assertEqual(third.compression, 1250.5)
        self.assertIn('tension blank - left unchanged', third.warnings)

    def test_duplicate_analysis_map_rows_are_all_refused(self):
        grid = [HEADED_GRID[0],
                [1.0, 1.0, 10.0, 0.0, 1.0, ''],
                [1.0, 1.0, 11.0, 0.0, 1.0, ''],
                [2.0, 2.0, 12.0, 0.0, 1.0, '']]
        parsed = parse_rows(grid)

        self.assertEqual([row.key for row in parsed.rows], [2])
        self.assertEqual([problem.sheet_row for problem in parsed.problems], [2, 3])

    def test_invalid_analysis_map_with_loads_is_a_problem(self):
        grid = [HEADED_GRID[0], [2.5, '', 10.0, 0.0, 1.0, ''],
                ['', '', None, None, None, '']]
        parsed = parse_rows(grid)

        self.assertEqual(parsed.rows, [])
        self.assertEqual(len(parsed.problems), 1)
        self.assertEqual(parsed.blank_row_count, 1)

    def test_cell_conversion(self):
        self.assertEqual(to_number(5), (5.0, None))
        self.assertEqual(to_number(None), (None, None))
        self.assertEqual(to_number('  '), (None, None))
        self.assertIsNotNone(to_number(True)[1])
        self.assertIn('#N/A', to_number('#N/A')[1])

    def test_sheet_name_and_column_helpers(self):
        self.assertEqual(find_sheet_name(['Instructions', 'drilled pier  DYNAMO import']),
                         'drilled pier  DYNAMO import')
        self.assertIsNone(find_sheet_name(['Drilled Pier Import']))
        self.assertEqual(SHEET_NAME, 'Drilled Pier Dynamo Import')
        self.assertEqual([column_letter(i) for i in (0, 6, 25, 26)],
                         ['A', 'G', 'Z', 'AA'])


def _grid_piers():
    # Element ids deliberately disagree with plan order.
    return [
        Pier(40, 20.0, 0.0),
        Pier(10, 0.0, 47.5),
        Pier(30, 20.0, 13.5),
        Pier(20, 0.0, 0.0),
        Pier(50, 0.0004, 13.5),  # within 0.001 ft of X = 0
    ]


class LocationOrderingTests(unittest.TestCase):
    def test_ram_orders_bottom_left_up_then_over(self):
        ordered = order_piers(_grid_piers(), SOURCE_RAM)

        self.assertEqual([pier.element_id for pier in ordered], [20, 50, 10, 40, 30])
        self.assertEqual([pier.number for pier in ordered], [1, 2, 3, 4, 5])
        self.assertEqual([pier.column for pier in ordered], [0, 0, 0, 1, 1])

    def test_etabs_keeps_creation_order_within_a_column(self):
        ordered = order_piers(_grid_piers(), SOURCE_ETABS)

        self.assertEqual([pier.element_id for pier in ordered], [10, 20, 50, 30, 40])

    def test_tolerance_controls_column_grouping(self):
        piers = [Pier(1, 0.0, 10.0), Pier(2, 0.004, 0.0)]

        default = order_piers(piers, SOURCE_RAM, DEFAULT_TOLERANCE_FT)
        coarse = order_piers(piers, SOURCE_RAM, 0.01)

        self.assertEqual([pier.element_id for pier in default], [1, 2])
        self.assertEqual([pier.element_id for pier in coarse], [2, 1])

    def test_quantize_rounds_half_up_consistently(self):
        self.assertEqual(quantize(0.0005), 1)
        self.assertEqual(quantize(-0.0004), 0)
        self.assertEqual(quantize(12.3456), 12346)

    def test_unknown_source_is_rejected(self):
        with self.assertRaises(ValueError):
            order_piers([], 'SAFE')

    def test_ambiguities_flag_coincident_and_near_columns(self):
        piers = [Pier(1, 0.0, 0.0), Pier(2, 0.0002, 0.0003),
                 Pier(3, 0.25, 10.0), Pier(4, 30.0, 0.0)]
        ordered = order_piers(piers, SOURCE_RAM)
        kinds = [finding.kind for finding in find_ambiguities(ordered, SOURCE_RAM)]

        self.assertEqual(kinds, ['coincident', 'near_column'])

    def test_etabs_ambiguity_lists_multi_pier_columns(self):
        ordered = order_piers(_grid_piers(), SOURCE_ETABS)
        findings = find_ambiguities(ordered, SOURCE_ETABS)

        self.assertEqual([finding.kind for finding in findings],
                         ['etabs_column', 'etabs_column'])
        self.assertEqual(findings[0].element_ids, (10, 20, 50))

    def test_tolerance_parsing(self):
        self.assertEqual(parse_tolerance(' 0.01 '), (0.01, None))
        self.assertIsNone(parse_tolerance('0')[0])
        self.assertIsNone(parse_tolerance('abc')[0])
        self.assertIsNone(parse_tolerance('5')[0])


class RowMatchingTests(unittest.TestCase):
    def test_rows_pair_by_analysis_map_and_report_leftovers(self):
        ordered = order_piers(_grid_piers(), SOURCE_RAM)
        grid = [HEADED_GRID[0],
                [1.0, '', 100.0, 0.0, 1.0, ''],
                [2.0, '', 200.0, 0.0, 2.0, ''],
                [4.0, '', 400.0, -5.0, 4.0, ''],
                [7.0, '', 700.0, 0.0, 7.0, ''],
                [8.0, '', 0.0, 0.0, 0.0, ''],
                [9.0, '', 0.0, 0.0, 0.0, '']]
        result = match_rows(ordered, parse_rows(grid).rows)

        self.assertEqual([(pier.element_id, row.compression) for pier, row in result.matches],
                         [(20, 100.0), (50, 200.0), (40, 400.0)])
        self.assertEqual([row.key for row in result.unmatched_rows], [7])
        self.assertEqual(result.zero_rows_beyond, 2)
        self.assertEqual([pier.number for pier in result.unmatched_piers], [3, 5])

    def test_legacy_positional_rows_follow_pier_order(self):
        ordered = order_piers(_grid_piers(), SOURCE_RAM)
        result = match_rows(ordered, parse_rows(LEGACY_GRID).rows)

        self.assertEqual([(pier.number, row.sheet_row) for pier, row in result.matches],
                         [(1, 2), (2, 3), (4, 5)])
        self.assertEqual([pier.number for pier in result.unmatched_piers], [3, 5])


if __name__ == '__main__':
    unittest.main()
