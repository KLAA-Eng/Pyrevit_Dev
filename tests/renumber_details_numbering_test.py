from __future__ import print_function

import os
import sys
import unittest


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from lib.renumber_details.numbering import (
    TEMP_PREFIX,
    final_numbers,
    plan_sheet,
    preview_rows,
)


def _apply(plan, current):
    """Apply a plan to a {key: number} sheet, enforcing Revit's rule.

    Revit rejects a Detail Number already held by another viewport on the
    sheet, so every individual write is checked against the others.
    """
    numbers = dict(current)
    for key, value in plan.temp_steps + plan.final_steps:
        holders = [other for other, number in numbers.items()
                   if number == value and other != key]
        if holders:
            raise AssertionError('{} collides with {}'.format(value, holders))
        numbers[key] = value
    return numbers


class FinalNumberTests(unittest.TestCase):
    def test_numbers_are_plain_integers_from_one(self):
        self.assertEqual(['1', '2', '3'], final_numbers(3))

    def test_no_twenty_detail_limit(self):
        self.assertEqual('25', final_numbers(25)[-1])


class PlanSheetTests(unittest.TestCase):
    def test_reversal_swaps_through_temporary_numbers(self):
        ordered = [('a', '3', 'A'), ('b', '2', 'B'), ('c', '1', 'C')]

        plan = plan_sheet(ordered)
        result = _apply(plan, {'a': '3', 'b': '2', 'c': '1'})

        self.assertEqual({'a': '1', 'b': '2', 'c': '3'}, result)
        self.assertEqual(2, plan.change_count)
        self.assertTrue(all(value.startswith(TEMP_PREFIX)
                            for _key, value in plan.temp_steps))

    def test_unchanged_viewports_are_not_written(self):
        plan = plan_sheet([('a', '1', 'A'), ('b', '2', 'B')])

        self.assertEqual([], plan.temp_steps)
        self.assertEqual([], plan.final_steps)

    def test_blank_and_text_numbers_are_replaced(self):
        ordered = [('a', None, 'A'), ('b', 'A1', 'B')]

        plan = plan_sheet(ordered)

        self.assertEqual({'a': '1', 'b': '2'},
                         _apply(plan, {'a': '', 'b': 'A1'}))

    def test_temporary_numbers_avoid_existing_text(self):
        ordered = [('a', TEMP_PREFIX + '1', 'A'), ('b', '1', 'B')]
        excluded = [('x', TEMP_PREFIX + '2', 'Legend')]

        plan = plan_sheet(ordered, excluded)

        temps = [value for _key, value in plan.temp_steps]
        self.assertNotIn(TEMP_PREFIX + '1', temps)
        self.assertNotIn(TEMP_PREFIX + '2', temps)
        _apply(plan, {'a': TEMP_PREFIX + '1', 'b': '1',
                      'x': TEMP_PREFIX + '2'})

    def test_excluded_conflict_blocks_by_default(self):
        ordered = [('a', '2', 'A'), ('b', '3', 'B')]
        excluded = [('key', '1', 'Key Plan')]

        plan = plan_sheet(ordered, excluded)

        self.assertTrue(plan.blocked)
        self.assertIn('1', plan.blocked_reason)
        self.assertEqual([], plan.final_steps)
        self.assertEqual('Blocked', preview_rows(plan)[0][4])

    def test_excluded_conflict_can_be_relocated(self):
        ordered = [('a', '2', 'A'), ('b', '3', 'B')]
        excluded = [('key', '1', 'Key Plan'), ('leg', '3x', 'Legend')]

        plan = plan_sheet(ordered, excluded, relocate_conflicts=True)
        result = _apply(plan, {'a': '2', 'b': '3', 'key': '1', 'leg': '3x'})

        self.assertFalse(plan.blocked)
        self.assertEqual('1', result['a'])
        self.assertEqual('2', result['b'])
        self.assertEqual('3', result['key'])
        self.assertEqual('3x', result['leg'])

    def test_relocation_skips_numbers_kept_by_other_viewports(self):
        ordered = [('a', '5', 'A')]
        excluded = [('key', '1', 'Key Plan'), ('leg', '2', 'Legend')]

        plan = plan_sheet(ordered, excluded, relocate_conflicts=True)
        result = _apply(plan, {'a': '5', 'key': '1', 'leg': '2'})

        self.assertEqual({'a': '1', 'key': '3', 'leg': '2'}, result)

    def test_preview_rows_show_order_and_status(self):
        plan = plan_sheet([('a', '2', 'Detail A'), ('b', '2x', 'Detail B'),
                           ('c', '3', 'Detail C')])

        rows = preview_rows(plan)

        self.assertEqual(['1', 'Detail A', '2', '1', 'Change'], rows[0])
        self.assertEqual(['3', 'Detail C', '3', '3', 'Unchanged'], rows[2])


if __name__ == '__main__':
    unittest.main()
