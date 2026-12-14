from __future__ import print_function

import os
import sys
import unittest


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB_DIR = os.path.join(PROJECT_ROOT, 'lib')
if LIB_DIR not in sys.path:
    sys.path.insert(0, LIB_DIR)


from beam_rxn_checker.capacity import (  # noqa: E402
    ASD, DOUBLE_ANGLE, DOUBLE_COPE, LRFD, NO_COPE, SHEAR_TAB, SINGLE_ANGLE,
    SINGLE_COPE, SMALLER_GIRDER, W_SIZES,
)
from beam_rxn_checker.checker import (  # noqa: E402
    ALL_VIEW_TYPES, END, END_TAG_FAMILY, START, START_TAG_FAMILY,
    STATUS_COLORS, STATUS_CUSTOM, STATUS_NO_SUPPORT, STATUS_NOT_CHECKED,
    STATUS_OK, SUPPORT_BEAM, SUPPORT_COLUMN, beam_rejection_reason,
    cope_for_support, default_view_type, evaluate_end, is_support_column,
    parse_reaction_text, reaction_parameter_name, report_sort_key, summarize,
    tag_end, view_matches,
)

W16 = W_SIZES.index('W16')
W18 = W_SIZES.index('W18')
W12 = W_SIZES.index('W12')
W40 = W_SIZES.index('W40')


class MemberFilterTests(unittest.TestCase):
    def test_qualifying_beam_has_no_rejection(self):
        self.assertIsNone(beam_rejection_reason('W Shapes', 'W16X26', 3, 20.0))

    def test_beam_rejections_explain_each_dynamo_filter(self):
        self.assertIn('Girder', beam_rejection_reason('W Shapes', 'W16X26', 4, 20.0))
        self.assertIn('Family', beam_rejection_reason('HSS-Rectangular', 'W16X26', 3, 20.0))
        self.assertIn('W8-W44', beam_rejection_reason('W Shapes', 'W6X9', 3, 20.0))
        self.assertIn('Length', beam_rejection_reason('W Shapes', 'W16X26', 3, 1.0))
        self.assertIn('Length', beam_rejection_reason('W Shapes', 'W16X26', 3, None))

    def test_support_columns_are_w_or_hss_families_over_one_foot(self):
        self.assertTrue(is_support_column('W Shapes-Column', 14.0))
        self.assertTrue(is_support_column('HSS Square-Column', 14.0))
        self.assertTrue(is_support_column('HSS Rectangular-Column', 14.0))
        self.assertFalse(is_support_column('Concrete-Rectangular-Column', 14.0))
        self.assertFalse(is_support_column('W Shapes-Column', 0.5))

    def test_tag_families_map_to_beam_ends(self):
        self.assertEqual(START, tag_end(START_TAG_FAMILY))
        self.assertEqual(END, tag_end(END_TAG_FAMILY))
        self.assertIsNone(tag_end('Structural Framing Tag'))
        self.assertEqual('Start Reaction - Total', reaction_parameter_name(START))
        self.assertEqual('End Reaction - Total', reaction_parameter_name(END))


class CopeTests(unittest.TestCase):
    def test_cope_follows_support_kind_and_relative_depth(self):
        self.assertEqual(NO_COPE, cope_for_support(W16, SUPPORT_COLUMN, None))
        self.assertEqual(SINGLE_COPE, cope_for_support(W16, SUPPORT_BEAM, W18))
        self.assertEqual(DOUBLE_COPE, cope_for_support(W16, SUPPORT_BEAM, W16))
        self.assertEqual(SMALLER_GIRDER, cope_for_support(W16, SUPPORT_BEAM, W12))
        self.assertEqual(SMALLER_GIRDER, cope_for_support(W16, SUPPORT_BEAM, None))


class EvaluateEndTests(unittest.TestCase):
    def test_no_support_or_several_supports_are_orange(self):
        none = evaluate_end(START, W16, 10.0, [], LRFD, SHEAR_TAB)
        self.assertEqual(STATUS_NO_SUPPORT, none['status'])
        self.assertIn('No supporting', none['reason'])
        two = evaluate_end(END, W16, 10.0, [(SUPPORT_COLUMN, None, 'C1'),
                                            (SUPPORT_BEAM, W18, 'W18 [2]')], LRFD, SHEAR_TAB)
        self.assertEqual(STATUS_NO_SUPPORT, two['status'])
        self.assertIn('2 possible supports at the end end', two['reason'])

    def test_reaction_below_capacity_is_blue(self):
        # LRFD shear tab, W16 single cope capacity is 61 k.
        result = evaluate_end(START, W16, 60.9, [(SUPPORT_BEAM, W18, 'W18X35')], LRFD, SHEAR_TAB)
        self.assertEqual(STATUS_OK, result['status'])
        self.assertEqual(SINGLE_COPE, result['cope'])
        self.assertEqual(61, result['capacity'])

    def test_reaction_equal_to_capacity_is_red(self):
        result = evaluate_end(START, W16, 61.0, [(SUPPORT_BEAM, W18, 'W18X35')], LRFD, SHEAR_TAB)
        self.assertEqual(STATUS_CUSTOM, result['status'])
        self.assertIn('61 k', result['reason'])

    def test_column_support_uses_no_cope_row(self):
        # ASD double angle, W16 no cope capacity is 58 k.
        result = evaluate_end(END, W16, 57.0, [(SUPPORT_COLUMN, None, 'Column')], ASD, DOUBLE_ANGLE)
        self.assertEqual(STATUS_OK, result['status'])
        self.assertEqual(58, result['capacity'])

    def test_smaller_girder_is_red_regardless_of_reaction(self):
        result = evaluate_end(START, W16, 1.0, [(SUPPORT_BEAM, W12, 'W12X14')], LRFD, DOUBLE_ANGLE)
        self.assertEqual(STATUS_CUSTOM, result['status'])
        self.assertIn('smaller', result['reason'])
        self.assertEqual([], result['passing'])

    def test_w40_beams_have_no_scheduled_capacity(self):
        result = evaluate_end(START, W40, 5.0, [(SUPPORT_COLUMN, None, 'C')], LRFD, SHEAR_TAB)
        self.assertEqual(STATUS_CUSTOM, result['status'])
        self.assertIn('No TYP Shear Tab capacity', result['reason'])

    def test_passing_lists_every_connection_type_that_works(self):
        # LRFD W16 single cope: tab 61, single angle 51, double angle 59.
        result = evaluate_end(START, W16, 55.0, [(SUPPORT_BEAM, W18, 'W18')], LRFD, SINGLE_ANGLE)
        self.assertEqual(STATUS_CUSTOM, result['status'])
        self.assertEqual([SHEAR_TAB, DOUBLE_ANGLE], result['passing'])

    def test_missing_reaction_is_not_checked(self):
        result = evaluate_end(START, W16, None, [(SUPPORT_BEAM, W18, 'W18')], LRFD, SHEAR_TAB)
        self.assertEqual(STATUS_NOT_CHECKED, result['status'])

    def test_status_colors_match_dynamo_palette(self):
        self.assertEqual((0, 128, 254), STATUS_COLORS[STATUS_OK])
        self.assertEqual((255, 127, 1), STATUS_COLORS[STATUS_NO_SUPPORT])
        self.assertEqual((206, 1, 1), STATUS_COLORS[STATUS_CUSTOM])
        self.assertNotIn(STATUS_NOT_CHECKED, STATUS_COLORS)


class HelperTests(unittest.TestCase):
    def test_parse_reaction_text(self):
        self.assertEqual(12.5, parse_reaction_text('12.5 k'))
        self.assertEqual(1200.0, parse_reaction_text('1,200 kip'))
        self.assertEqual(-3.0, parse_reaction_text('-3'))
        self.assertIsNone(parse_reaction_text('TBD'))
        self.assertIsNone(parse_reaction_text(None))

    def test_default_view_type_prefers_dynamo_family(self):
        self.assertEqual('_Dynamo', default_view_type(['Floor Plan', '_Dynamo']))
        self.assertEqual(ALL_VIEW_TYPES, default_view_type(['Floor Plan']))

    def test_view_matches_type_and_text(self):
        self.assertTrue(view_matches('L2 Framing', '_Dynamo', '_Dynamo', ''))
        self.assertFalse(view_matches('L2 Framing', 'Floor Plan', '_Dynamo', ''))
        self.assertTrue(view_matches('L2 Framing', 'Floor Plan', ALL_VIEW_TYPES, 'framing'))
        self.assertFalse(view_matches('L2 Framing', 'Floor Plan', ALL_VIEW_TYPES, 'roof'))

    def test_summary_and_report_order(self):
        rows = [{'status': STATUS_OK, 'view': 'A', 'tag_id': 1},
                {'status': STATUS_CUSTOM, 'view': 'B', 'tag_id': 3},
                {'status': STATUS_NO_SUPPORT, 'view': 'A', 'tag_id': 2},
                {'status': STATUS_CUSTOM, 'view': 'A', 'tag_id': 4}]
        counts = summarize(rows)
        self.assertEqual(2, counts[STATUS_CUSTOM])
        self.assertEqual(0, counts[STATUS_NOT_CHECKED])
        ordered = [row['tag_id'] for row in sorted(rows, key=report_sort_key)]
        self.assertEqual([4, 3, 2, 1], ordered)


if __name__ == '__main__':
    unittest.main()
