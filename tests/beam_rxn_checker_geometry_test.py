from __future__ import print_function

import math
import os
import sys
import unittest


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB_DIR = os.path.join(PROJECT_ROOT, 'lib')
if LIB_DIR not in sys.path:
    sys.path.insert(0, LIB_DIR)


from beam_rxn_checker.geometry import (  # noqa: E402
    SegmentIndex,
    point_on_segment,
    shift_z,
    trim_segment,
    z_offset_shift,
)


class PointOnSegmentTests(unittest.TestCase):
    def test_point_inside_and_at_ends_is_on_segment(self):
        self.assertTrue(point_on_segment((5.0, 0.0, 10.0), (0.0, 0.0, 10.0), (30.0, 0.0, 10.0)))
        self.assertTrue(point_on_segment((0.0, 0.0, 10.0), (0.0, 0.0, 10.0), (30.0, 0.0, 10.0)))
        self.assertTrue(point_on_segment((30.0, 0.0, 10.0), (0.0, 0.0, 10.0), (30.0, 0.0, 10.0)))

    def test_offset_or_beyond_end_is_not_on_segment(self):
        girder = ((0.0, 0.0, 10.0), (30.0, 0.0, 10.0))
        self.assertFalse(point_on_segment((5.0, 0.01, 10.0), *girder))
        self.assertFalse(point_on_segment((5.0, 0.0, 10.01), *girder))
        self.assertFalse(point_on_segment((30.01, 0.0, 10.0), *girder))

    def test_tolerance_is_essentially_exact_like_dynamo(self):
        girder = ((0.0, 0.0, 10.0), (30.0, 0.0, 10.0))
        self.assertTrue(point_on_segment((5.0, 1e-9, 10.0), *girder))
        self.assertFalse(point_on_segment((5.0, 1e-6, 10.0), *girder))

    def test_degenerate_segment_never_matches(self):
        self.assertFalse(point_on_segment((1.0, 1.0, 1.0), (1.0, 1.0, 1.0), (1.0, 1.0, 1.0)))

    def test_vertical_column_line_contains_points_within_height(self):
        column = ((10.0, 10.0, 0.0), (10.0, 10.0, 14.0))
        self.assertTrue(point_on_segment((10.0, 10.0, 14.0), *column))
        self.assertTrue(point_on_segment((10.0, 10.0, 7.0), *column))
        self.assertFalse(point_on_segment((10.0, 10.0, 14.5), *column))


class TrimAndShiftTests(unittest.TestCase):
    def test_trim_keeps_inner_part_so_end_to_end_beams_do_not_match(self):
        start, end = trim_segment((0.0, 0.0, 0.0), (100.0, 0.0, 0.0))
        self.assertAlmostEqual(0.1, start[0])
        self.assertAlmostEqual(99.9, end[0])
        self.assertFalse(point_on_segment((100.0, 0.0, 0.0), start, end))
        self.assertTrue(point_on_segment((50.0, 0.0, 0.0), start, end))

    def test_level_member_shifts_by_full_z_offset(self):
        self.assertAlmostEqual(-0.5, z_offset_shift((0, 0, 10), (20, 0, 10), -0.5))
        self.assertEqual(0.0, z_offset_shift((0, 0, 10), (20, 0, 10), 0.0))

    def test_sloped_member_shift_uses_cosine_of_slope(self):
        shift = z_offset_shift((0, 0, 0), (3, 4, 12), 1.0)
        self.assertAlmostEqual(5.0 / 13.0, shift)

    def test_vertical_member_cannot_be_shifted(self):
        self.assertIsNone(z_offset_shift((0, 0, 0), (0, 0, 10), 1.0))

    def test_shift_z_moves_only_elevation(self):
        self.assertEqual((1.0, 2.0, 2.5), shift_z((1.0, 2.0, 3.0), -0.5))


class SegmentIndexTests(unittest.TestCase):
    def _index(self):
        index = SegmentIndex(cell_size=10.0)
        index.add(('beam', 1), *trim_segment((0.0, 0.0, 10.0), (60.0, 0.0, 10.0)))
        index.add(('beam', 2), *trim_segment((60.0, 0.0, 10.0), (90.0, 0.0, 10.0)))
        index.add(('column', 3), (60.0, 0.0, 0.0), (60.0, 0.0, 10.0))
        return index

    def test_beam_framing_into_girder_finds_only_the_girder(self):
        self.assertEqual([('beam', 1)], self._index().matches((25.0, 0.0, 10.0)))

    def test_point_at_column_ignores_trimmed_girder_ends(self):
        self.assertEqual([('column', 3)], self._index().matches((60.0, 0.0, 10.0)))

    def test_exclude_skips_the_beam_itself(self):
        self.assertEqual([], self._index().matches((25.0, 0.0, 10.0), exclude=('beam', 1)))

    def test_matches_agree_with_brute_force(self):
        index = SegmentIndex(cell_size=7.0)
        segments = {}
        for i in range(12):
            angle = i * math.pi / 6.0
            start = (5.0 * i, -3.0 * i, 10.0)
            end = (start[0] + 25.0 * math.cos(angle), start[1] + 25.0 * math.sin(angle), 10.0)
            segments[('beam', i)] = (start, end)
            index.add(('beam', i), start, end)
        probes = [segment[0] for segment in segments.values()]
        probes += [tuple((a + b) / 2.0 for a, b in zip(*segment)) for segment in segments.values()]
        for probe in probes:
            expected = sorted(key for key, (a, b) in segments.items() if point_on_segment(probe, a, b))
            self.assertEqual(expected, index.matches(probe))


if __name__ == '__main__':
    unittest.main()
