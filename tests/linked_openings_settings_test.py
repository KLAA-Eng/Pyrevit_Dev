from __future__ import print_function

import os
import sys
import unittest


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from lib.linked_openings.settings import (
    DEFAULT_DOOR_TYPE,
    DEFAULT_SETTINGS,
    DEFAULT_WINDOW_TYPE,
    SCOPE_ALL,
    first_available,
    format_feet,
    normalize_settings,
    parse_number,
    settings_for_storage,
)


class SettingsTests(unittest.TestCase):
    def test_defaults_match_the_dynamo_graph(self):
        settings, errors = normalize_settings({})
        self.assertEqual([], errors)
        self.assertEqual(DEFAULT_DOOR_TYPE, settings['door_type'])
        self.assertEqual(DEFAULT_WINDOW_TYPE, settings['window_type'])
        self.assertEqual(1.0, settings['tolerance'])
        for key in ('window_width_increase', 'window_height_increase',
                    'door_width_increase', 'door_height_increase'):
            self.assertEqual(0.0, settings[key])

    def test_parses_dialog_text(self):
        settings, errors = normalize_settings({
            'tolerance': ' 1.5 ', 'door_width_increase': '0.25',
            'window_height_increase': '-0.5', 'scope': SCOPE_ALL,
            'place_doors': False})
        self.assertEqual([], errors)
        self.assertEqual(1.5, settings['tolerance'])
        self.assertEqual(0.25, settings['door_width_increase'])
        self.assertEqual(-0.5, settings['window_height_increase'])
        self.assertEqual(SCOPE_ALL, settings['scope'])
        self.assertFalse(settings['place_doors'])
        self.assertTrue(settings['place_windows'])

    def test_rejects_invalid_numbers_and_ranges(self):
        _, errors = normalize_settings({'tolerance': 'abc'})
        self.assertEqual(1, len(errors))
        _, errors = normalize_settings({'tolerance': '0'})
        self.assertEqual(1, len(errors))
        _, errors = normalize_settings({'door_height_increase': '50'})
        self.assertEqual(1, len(errors))
        _, errors = normalize_settings({'place_doors': False, 'place_windows': 'false'})
        self.assertEqual(1, len(errors))

    def test_unknown_scope_falls_back_to_default(self):
        settings, _ = normalize_settings({'scope': 'Everything'})
        self.assertEqual(DEFAULT_SETTINGS['scope'], settings['scope'])

    def test_storage_round_trip(self):
        original, _ = normalize_settings({'tolerance': '2.25', 'place_windows': False,
                                          'door_type': 'Custom:Type'})
        restored, errors = normalize_settings(settings_for_storage(original))
        self.assertEqual([], errors)
        self.assertEqual(original, restored)

    def test_parse_number_rejects_non_finite_and_booleans(self):
        self.assertIsNone(parse_number('nan'))
        self.assertIsNone(parse_number('inf'))
        self.assertIsNone(parse_number(True))
        self.assertIsNone(parse_number(''))
        self.assertEqual(1250.0, parse_number('1,250'))

    def test_format_feet_is_compact(self):
        self.assertEqual('1', format_feet(1.0))
        self.assertEqual('0.25', format_feet(0.25))
        self.assertEqual('0', format_feet(-0.0))

    def test_first_available_respects_candidate_order(self):
        self.assertEqual('Door Width', first_available(['Width', 'Door Width'],
                                                       ('Door Width', 'Width')))
        self.assertIsNone(first_available(['Depth'], ('Width',)))


if __name__ == '__main__':
    unittest.main()
