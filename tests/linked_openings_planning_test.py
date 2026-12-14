from __future__ import print_function

import os
import sys
import unittest


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from lib.linked_openings.planning import (
    CATEGORY_DUPLICATE,
    CATEGORY_NO_WALL,
    CATEGORY_OVERLAP,
    CATEGORY_PAST_END,
    CATEGORY_VERTICAL,
    find_host_wall,
    increased_size,
    is_duplicate,
    nearest_level,
    plan_openings,
    project_onto_wall,
    rectangles_overlap,
    summarize_reasons,
    wall_band,
)
from lib.linked_openings.settings import DEFAULT_SETTINGS


def _wall(wall_id, start, end, normal=(0.0, -1.0), band=(-0.5, 0.5), z_min=0.0, z_max=12.0):
    return {'id': wall_id, 'start': start, 'end': end, 'normal': normal,
            'band': band, 'z_min': z_min, 'z_max': z_max}


def _candidate(key, point, kind='window', sill_z=3.0, level_z=0.0, width=3.0,
               height=4.0, reason=None):
    return {'key': key, 'label': 'Linked {}'.format(key), 'kind': kind,
            'point': point, 'sill_z': sill_z, 'level_z': level_z,
            'width': width, 'height': height, 'reason': reason}


LEVELS = [{'id': 1, 'elevation': 0.0}, {'id': 2, 'elevation': 12.0}]


class GeometryTests(unittest.TestCase):
    def test_projection_returns_distance_along_and_signed_offset(self):
        wall = _wall(1, (0.0, 0.0), (10.0, 0.0), normal=(0.0, 1.0))
        t, s = project_onto_wall(wall, (4.0, -0.25))
        self.assertAlmostEqual(4.0, t)
        self.assertAlmostEqual(-0.25, s)

    def test_zero_length_wall_has_no_projection(self):
        self.assertIsNone(project_onto_wall(_wall(1, (1.0, 1.0), (1.0, 1.0)), (1.0, 1.0)))

    def test_wall_band_follows_location_line(self):
        self.assertEqual((-0.5, 0.5), wall_band(0, 1.0))
        self.assertEqual((-1.0, 0.0), wall_band(2, 1.0))
        self.assertEqual((0.0, 1.0), wall_band(3, 1.0))
        self.assertEqual((-1.0, 1.0), wall_band(4, 1.0))

    def test_rectangles_touching_at_an_edge_do_not_overlap(self):
        self.assertFalse(rectangles_overlap((0, 3, 0, 7), (3, 6, 0, 7)))
        self.assertTrue(rectangles_overlap((0, 3.5, 0, 7), (3, 6, 0, 7)))
        self.assertFalse(rectangles_overlap((0, 3, 0, 7), (0, 3, 7, 9)))


class HostWallTests(unittest.TestCase):
    def test_chooses_nearest_wall_within_tolerance(self):
        near = _wall(5, (0.0, 0.0), (20.0, 0.0))
        far = _wall(3, (0.0, 1.4), (20.0, 1.4))
        result = find_host_wall([far, near], (10.0, 0.2), 3.0, 3.0, 4.0, 1.0)
        self.assertEqual('ok', result['status'])
        self.assertEqual(5, result['wall_id'])
        self.assertAlmostEqual(10.0, result['t'])

    def test_offset_double_wall_needs_a_larger_tolerance(self):
        wall = _wall(1, (0.0, 0.0), (20.0, 0.0))
        self.assertEqual(CATEGORY_NO_WALL,
                         find_host_wall([wall], (10.0, 2.0), 3.0, 3.0, 4.0, 1.0)['category'])
        self.assertEqual('ok', find_host_wall([wall], (10.0, 2.0), 3.0, 3.0, 4.0, 2.0)['status'])

    def test_angled_wall_is_matched_by_its_line_not_its_bounding_box(self):
        wall = _wall(1, (0.0, 0.0), (10.0, 10.0), normal=(0.7071067811865476, -0.7071067811865476))
        # (8, 2) is inside the wall's axis-aligned box but 4.2 ft from the wall.
        self.assertEqual('skip', find_host_wall([wall], (8.0, 2.0), 3.0, 1.0, 4.0, 1.0)['status'])
        self.assertEqual('ok', find_host_wall([wall], (5.2, 4.9), 3.0, 1.0, 4.0, 1.0)['status'])

    def test_opening_past_wall_end_is_reported_as_spanning_walls(self):
        wall = _wall(7, (0.0, 0.0), (10.0, 0.0))
        result = find_host_wall([wall], (9.0, 0.0), 3.0, 3.0, 4.0, 1.0)
        self.assertEqual(CATEGORY_PAST_END, result['category'])
        self.assertIn('7', result['reason'])

    def test_opening_taller_than_wall_is_reported_as_spanning_walls(self):
        wall = _wall(7, (0.0, 0.0), (10.0, 0.0), z_max=6.0)
        result = find_host_wall([wall], (5.0, 0.0), 3.0, 3.0, 4.0, 1.0)
        self.assertEqual(CATEGORY_VERTICAL, result['category'])

    def test_stacked_walls_choose_the_one_containing_mid_height(self):
        lower = _wall(1, (0.0, 0.0), (10.0, 0.0), z_min=0.0, z_max=12.0)
        upper = _wall(2, (0.0, 0.0), (10.0, 0.0), z_min=12.0, z_max=24.0)
        result = find_host_wall([lower, upper], (5.0, 0.0), 15.0, 3.0, 4.0, 1.0)
        self.assertEqual(2, result['wall_id'])

    def test_tie_resolves_to_lowest_wall_id(self):
        first = _wall(9, (0.0, 0.0), (10.0, 0.0))
        second = _wall(4, (0.0, 0.0), (10.0, 0.0))
        self.assertEqual(4, find_host_wall([first, second], (5.0, 0.0), 3.0, 3.0, 4.0, 1.0)['wall_id'])


class LevelAndSizeTests(unittest.TestCase):
    def test_nearest_level_prefers_closest_then_lower(self):
        self.assertEqual(2, nearest_level(LEVELS, 11.0)['id'])
        self.assertEqual(1, nearest_level(LEVELS, 6.0)['id'])
        self.assertIsNone(nearest_level([], 3.0))

    def test_increases_apply_per_kind(self):
        settings = dict(DEFAULT_SETTINGS, door_width_increase=0.5, door_height_increase=0.25,
                        window_width_increase=1.0)
        self.assertEqual((3.5, 7.25), increased_size('door', 3.0, 7.0, settings))
        self.assertEqual((4.0, 4.0), increased_size('window', 3.0, 4.0, settings))

    def test_non_positive_size_is_rejected(self):
        settings = dict(DEFAULT_SETTINGS, window_width_increase=-3.0)
        self.assertIsNone(increased_size('window', 3.0, 4.0, settings))
        self.assertIsNone(increased_size('window', None, 4.0, DEFAULT_SETTINGS))


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.walls = [_wall(10, (0.0, 0.0), (30.0, 0.0), z_max=24.0)]

    def test_plans_location_level_and_relative_sill(self):
        planned, skipped = plan_openings(
            [_candidate(1, (5.0, 0.1), sill_z=15.0, level_z=11.8)],
            self.walls, LEVELS, [], DEFAULT_SETTINGS)
        self.assertEqual([], skipped)
        entry = planned[0]
        self.assertEqual(10, entry['wall_id'])
        self.assertEqual(2, entry['level_id'])
        self.assertAlmostEqual(3.0, entry['sill_height'])
        self.assertEqual((5.0, 0.1, 15.0), entry['location'])

    def test_precheck_reasons_pass_through(self):
        candidate = _candidate(1, (5.0, 0.0), reason='Hosted in a curtain wall')
        candidate['category'] = 'Curtain wall'
        planned, skipped = plan_openings([candidate], self.walls, LEVELS, [], DEFAULT_SETTINGS)
        self.assertEqual([], planned)
        self.assertEqual('Curtain wall', skipped[0]['category'])

    def test_overlapping_increased_openings_keep_the_first_and_report_the_second(self):
        settings = dict(DEFAULT_SETTINGS, window_width_increase=1.0)
        candidates = [_candidate(2, (8.5, 0.0)), _candidate(1, (5.0, 0.0))]
        planned, skipped = plan_openings(candidates, self.walls, LEVELS, [], settings)
        self.assertEqual([1], [entry['key'] for entry in planned])
        self.assertEqual(CATEGORY_OVERLAP, skipped[0]['category'])
        self.assertIn('1', skipped[0]['reason'])

    def test_without_increase_adjacent_openings_both_place(self):
        candidates = [_candidate(1, (5.0, 0.0)), _candidate(2, (8.0, 0.0))]
        planned, skipped = plan_openings(candidates, self.walls, LEVELS, [], DEFAULT_SETTINGS)
        self.assertEqual(2, len(planned))
        self.assertEqual([], skipped)

    def test_existing_opening_of_chosen_type_is_a_duplicate(self):
        existing = [{'id': 77, 'wall_id': 10, 'kind': 'window',
                     't0': 3.55, 't1': 6.55, 'z0': 3.02, 'z1': 7.02}]
        planned, skipped = plan_openings([_candidate(1, (5.0, 0.0))], self.walls, LEVELS,
                                         existing, DEFAULT_SETTINGS)
        self.assertEqual([], planned)
        self.assertEqual(CATEGORY_DUPLICATE, skipped[0]['category'])
        self.assertIn('77', skipped[0]['reason'])

    def test_existing_other_opening_overlap_is_reported_not_duplicated(self):
        existing = [{'id': 78, 'wall_id': 10, 'kind': None,
                     't0': 3.5, 't1': 6.5, 'z0': 3.0, 'z1': 7.0}]
        planned, skipped = plan_openings([_candidate(1, (5.0, 0.0))], self.walls, LEVELS,
                                         existing, DEFAULT_SETTINGS)
        self.assertEqual([], planned)
        self.assertEqual(CATEGORY_OVERLAP, skipped[0]['category'])

    def test_door_does_not_duplicate_an_existing_window_type(self):
        existing = [{'id': 79, 'wall_id': 10, 'kind': 'window',
                     't0': 20.0, 't1': 23.0, 'z0': 0.0, 'z1': 7.0}]
        self.assertIsNone(is_duplicate('door', 10, 21.5, 0.0, existing))
        self.assertIsNotNone(is_duplicate('window', 10, 21.5, 0.0, existing))

    def test_summary_groups_by_category(self):
        settings = dict(DEFAULT_SETTINGS, window_width_increase=1.0)
        candidates = [_candidate(1, (5.0, 0.0)), _candidate(2, (8.5, 0.0)),
                      _candidate(3, (8.0, 9.0)), _candidate(4, (29.5, 0.0), width=2.0)]
        planned, skipped = plan_openings(candidates, self.walls, LEVELS, [], settings)
        summary = dict(summarize_reasons(skipped))
        self.assertEqual(1, len(planned))
        self.assertEqual({CATEGORY_OVERLAP: 1, CATEGORY_NO_WALL: 1, CATEGORY_PAST_END: 1},
                         summary)


if __name__ == '__main__':
    unittest.main()
