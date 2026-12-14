from __future__ import print_function

import os
import sys
import unittest


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from lib.renumber_details.layout import ViewportBox, order_viewports


# The whitepaper figure is about 860 px across a 36 in (3 ft) sheet.
PX = 3.0 / 860.0


def _figure_box(key, left, top, right, bottom):
    """Build a viewport from whitepaper pixel coordinates (Y down).

    The title sits just below the detail, starting at its symbol to the left
    and running to the detail's right edge, as in the KL&A standard sheet.
    """
    box = (left * PX, (1000 - bottom) * PX, right * PX, (1000 - top) * PX)
    label = ((left - 15) * PX, (1000 - bottom - 20) * PX,
             right * PX, (1000 - bottom - 5) * PX)
    return ViewportBox(key, box, label=label, name='Detail ' + key)


# Whitepaper columns and rows (pixel coordinates measured from the figure).
COLUMNS = {1: (210, 296), 2: (351, 438), 3: (513, 600), 4: (647, 732)}
ROWS = {1: (717, 802), 2: (592, 677), 3: (471, 556), 4: (357, 442)}


def _cell(key, first_column, last_column, row):
    left = COLUMNS[first_column][0]
    right = COLUMNS[last_column][1]
    top, bottom = ROWS[row]
    return _figure_box(key, left, top, right, bottom)


def _grid(columns, rows, width=0.5, height=0.4, gap=0.1, title=True):
    """Return single-wide details on a regular grid keyed 'c{col}r{row}'.

    Column 1 is the leftmost and row 1 the bottom row.
    """
    items = []
    for column in range(1, columns + 1):
        for row in range(1, rows + 1):
            x0 = 0.2 + (column - 1) * (width + gap)
            y0 = 0.2 + (row - 1) * (height + gap)
            box = (x0, y0, x0 + width, y0 + height)
            label = (x0 - 0.02, y0 - 0.06, x0 + width, y0 - 0.02)
            key = 'c{}r{}'.format(column, row)
            items.append(ViewportBox(key, box, label if title else None))
    return items


class StandardLayoutTests(unittest.TestCase):
    def test_single_columns_read_up_each_column_from_the_right(self):
        result = order_viewports(_grid(3, 3))

        self.assertEqual(
            ['c3r1', 'c3r2', 'c3r3', 'c2r1', 'c2r2', 'c2r3',
             'c1r1', 'c1r2', 'c1r3'],
            result.order)
        self.assertEqual([], result.warnings)

    def test_input_order_does_not_change_the_result(self):
        items = _grid(4, 2)
        expected = order_viewports(items).order

        self.assertEqual(expected, order_viewports(reversed(items)).order)

    def test_columns_with_different_detail_counts(self):
        items = _grid(2, 3)
        items = [item for item in items if item.key != 'c2r3']

        result = order_viewports(items)

        self.assertEqual(['c2r1', 'c2r2', 'c1r1', 'c1r2', 'c1r3'],
                         result.order)

    def test_double_wide_in_bottom_row_reads_rows_right_to_left(self):
        # The Dynamo graph's supported case: a double-wide detail at the
        # bottom of a double column with pairs above it.
        items = [
            _cell('A', 3, 4, 1),
            _cell('B', 4, 4, 2), _cell('C', 3, 3, 2),
            _cell('D', 4, 4, 3), _cell('E', 3, 3, 3),
        ]

        result = order_viewports(items)

        self.assertEqual(['A', 'B', 'C', 'D', 'E'], result.order)
        self.assertEqual([[['A'], ['B', 'C'], ['D', 'E']]], result.bands)
        self.assertEqual([], result.warnings)

    def test_titles_align_rows_when_outline_bottoms_differ(self):
        # A short detail sits higher in its cell than its taller neighbor.
        # Their titles share a line, so they are one row read right to left.
        wide = ViewportBox('wide', (0.2, 1.4, 1.3, 1.8),
                           label=(0.18, 1.34, 1.3, 1.38))
        right = ViewportBox('right', (0.8, 1.0, 1.3, 1.3),
                            label=(0.78, 0.64, 1.3, 0.68))
        left = ViewportBox('left', (0.2, 0.7, 0.7, 1.3),
                           label=(0.18, 0.64, 0.7, 0.68))

        result = order_viewports([wide, left, right])

        self.assertEqual(['right', 'left', 'wide'], result.order)


class WhitepaperKnownFailureTests(unittest.TestCase):
    def test_double_wide_above_double_column_figure(self):
        # Whitepaper page 3: the letters show the intended order. Dynamo
        # numbered the A column correctly but misnumbered the G/H columns.
        items = [
            _cell('M', 1, 1, 4), _cell('L', 2, 2, 4), _cell('F', 3, 4, 4),
            _cell('K', 1, 1, 3), _cell('J', 2, 2, 3),
            _cell('E', 3, 3, 3), _cell('D', 4, 4, 3),
            _cell('I', 1, 2, 2), _cell('C', 3, 3, 2), _cell('B', 4, 4, 2),
            _cell('H', 1, 1, 1), _cell('G', 2, 2, 1), _cell('A', 3, 4, 1),
        ]

        result = order_viewports(items)

        self.assertEqual(list('ABCDEFGHIJKLM'), result.order)
        self.assertEqual([], result.warnings)

    def test_oversized_outline_keeps_standard_order_and_is_reported(self):
        # Whitepaper page 4: one detail's outline spills into its neighbors
        # because of stray elements or no crop. Its title still marks its
        # cell, so the order is unaffected, but the user is warned.
        items = _grid(3, 3)
        for item in items:
            if item.key == 'c1r2':
                item.box = (item.box[0], item.box[1] - 0.15,
                            item.box[2] + 0.45, item.box[3] + 0.35)

        result = order_viewports(items)

        self.assertEqual(
            ['c3r1', 'c3r2', 'c3r3', 'c2r1', 'c2r2', 'c2r3',
             'c1r1', 'c1r2', 'c1r3'],
            result.order)
        self.assertTrue(result.is_ambiguous)
        self.assertTrue(any('overlap' in warning
                            for warning in result.warnings))

    def test_oversized_outline_without_titles_is_flagged(self):
        items = _grid(2, 2, title=False)
        for item in items:
            if item.key == 'c1r1':
                item.box = (item.box[0], item.box[1],
                            item.box[2] + 0.3, item.box[3] + 0.3)

        result = order_viewports(items)

        self.assertTrue(any('no title' in warning
                            for warning in result.warnings))


class AmbiguityTests(unittest.TestCase):
    def test_half_row_offset_is_reported(self):
        items = [
            ViewportBox('low', (1.0, 0.2, 1.5, 0.6)),
            ViewportBox('wide', (0.4, 1.0, 1.5, 1.3)),
            ViewportBox('half', (0.4, 0.35, 0.9, 0.75)),
        ]

        result = order_viewports(items)

        self.assertTrue(any('not clearly in the same row' in warning
                            for warning in result.warnings))

    def test_partial_column_overlap_is_reported_but_not_linked(self):
        items = [
            ViewportBox('right', (1.0, 0.2, 1.5, 0.6)),
            ViewportBox('left', (0.6, 0.2, 1.08, 0.6)),
        ]

        result = order_viewports(items)

        self.assertEqual(['right', 'left'], result.order)
        self.assertEqual(2, len(result.bands))
        self.assertTrue(any('partly share a column' in warning
                            for warning in result.warnings))

    def test_wide_band_of_three_columns_is_reported(self):
        items = _grid(3, 1)
        items.append(ViewportBox('banner', (0.2, 0.8, 1.9, 1.2)))

        result = order_viewports(items)

        self.assertEqual(['c3r1', 'c2r1', 'c1r1', 'banner'], result.order)
        self.assertTrue(any('3 columns' in warning
                            for warning in result.warnings))


class EdgeCaseTests(unittest.TestCase):
    def test_empty_sheet(self):
        result = order_viewports([])

        self.assertEqual([], result.order)
        self.assertFalse(result.is_ambiguous)

    def test_single_viewport(self):
        result = order_viewports([ViewportBox(7, (0, 0, 1, 1))])

        self.assertEqual([7], result.order)

    def test_duplicate_keys_raise(self):
        with self.assertRaises(ValueError):
            order_viewports([ViewportBox(1, (0, 0, 1, 1)),
                             ViewportBox(1, (2, 0, 3, 1))])

    def test_reversed_corners_are_normalized(self):
        item = ViewportBox('x', (1.0, 2.0, 0.0, 0.5))

        self.assertEqual((0.0, 0.5, 1.0, 2.0), item.box)


if __name__ == '__main__':
    unittest.main()
