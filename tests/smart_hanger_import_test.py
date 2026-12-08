from __future__ import print_function

import os
import sys
import unittest


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (PROJECT_ROOT, os.path.join(PROJECT_ROOT, 'lib')):
    if path not in sys.path:
        sys.path.insert(0, path)


from lib.smart_hanger_import import (
    ScheduleError,
    cell_text,
    integer_value,
    natural_key,
    number_value,
    plan_summary,
    plan_sync,
    read_schedule,
)


HEADER = ['Mark', 'Designation', 'Fastener-Hdr', 'Fastener-Jst', 'Fastener-TF',
          'Header', 'Joist', 'Bearing', 'Uplift', 'Remarks']


def _grid(*rows):
    return [list(HEADER)] + [list(row) for row in rows]


def _row(mark, bearing=1430.0):
    return [mark, 'IUS2.06/14', '(12)3"x0.148"', '--', '(2)Strong-Grip',
            '(2)14" LVL', '14" TJI 210', bearing, 70.0, 'a']


class CellTextTest(unittest.TestCase):

    def test_whole_floats_drop_the_decimal(self):
        self.assertEqual(cell_text(1430.0), '1430')
        self.assertEqual(cell_text(2.5), '2.5')

    def test_text_is_trimmed_and_blanks_are_empty(self):
        self.assertEqual(cell_text('  H1 '), 'H1')
        self.assertEqual(cell_text(None), '')
        self.assertEqual(cell_text(''), '')

    def test_booleans_read_as_yes_no(self):
        self.assertEqual(cell_text(True), 'Yes')
        self.assertEqual(cell_text(False), 'No')


class ReadScheduleTest(unittest.TestCase):

    def test_rows_carry_every_header_as_a_parameter(self):
        schedule = read_schedule(_grid(_row('H1')))
        self.assertEqual(schedule['headers'], HEADER)
        row = schedule['rows'][0]
        self.assertEqual(row['row'], 2)
        self.assertEqual(row['mark'], 'H1')
        self.assertEqual(dict(row['values'])['Bearing'], '1430')
        self.assertEqual(dict(row['values'])['Fastener-Hdr'], '(12)3"x0.148"')
        self.assertEqual(schedule['warnings'], [])

    def test_blank_rows_are_skipped_quietly(self):
        schedule = read_schedule(_grid(_row('H1'), [''] * 9, [None] * 10))
        self.assertEqual([r['mark'] for r in schedule['rows']], ['H1'])
        self.assertEqual(schedule['warnings'], [])

    def test_row_with_values_but_no_mark_is_noted(self):
        schedule = read_schedule(_grid(_row('')))
        self.assertEqual(schedule['rows'], [])
        self.assertIn('Row 2', schedule['warnings'][0])

    def test_repeated_mark_keeps_first_row(self):
        schedule = read_schedule(_grid(_row('H1', 100.0), _row('h1', 200.0)))
        self.assertEqual(len(schedule['rows']), 1)
        self.assertEqual(dict(schedule['rows'][0]['values'])['Bearing'], '100')
        self.assertIn('repeats row 2', schedule['warnings'][0])

    def test_invalid_type_name_is_skipped(self):
        schedule = read_schedule(_grid(_row('H1:A'), _row('H2')))
        self.assertEqual([r['mark'] for r in schedule['rows']], ['H2'])
        self.assertIn(':', schedule['warnings'][0])

    def test_columns_match_by_header_not_position(self):
        grid = [['', ''], ['Remarks', 'mark', ''], ['note', 'H7', 'stray']]
        schedule = read_schedule(grid)
        row = schedule['rows'][0]
        self.assertEqual(row['row'], 3)
        self.assertEqual(row['mark'], 'H7')
        self.assertEqual(row['values'], [('Remarks', 'note'), ('mark', 'H7')])

    def test_short_rows_read_missing_cells_as_blank(self):
        schedule = read_schedule([['Mark', 'Remarks'], ['H1']])
        self.assertEqual(schedule['rows'][0]['values'], [('Mark', 'H1'), ('Remarks', '')])

    def test_duplicate_header_uses_first(self):
        schedule = read_schedule([['Mark', 'Joist', 'Joist'], ['H1', 'a', 'b']])
        self.assertEqual(schedule['rows'][0]['values'], [('Mark', 'H1'), ('Joist', 'a')])
        self.assertEqual(len(schedule['warnings']), 1)

    def test_missing_mark_column_or_empty_sheet_raises(self):
        with self.assertRaises(ScheduleError):
            read_schedule([['Designation'], ['IUS']])
        with self.assertRaises(ScheduleError):
            read_schedule([[None, ''], []])


class PlanSyncTest(unittest.TestCase):

    def _rows(self, *marks):
        return read_schedule(_grid(*[_row(m) for m in marks]))['rows']

    def test_dynamo_rules(self):
        existing = {'H_Dummy': 0, 'H1': 3, 'H2': 0, 'H16': 0, 'H18': 2}
        plan = plan_sync(self._rows('H1', 'H2', 'H3', 'H10'), existing)
        self.assertEqual([r['mark'] for r in plan['create']], ['H3', 'H10'])
        self.assertEqual([n for n, _ in plan['update']], ['H1', 'H2'])
        self.assertEqual(plan['delete'], ['H16'])
        self.assertEqual(plan['keep'], [('H18', 2)])
        self.assertEqual(plan['warnings'], [])

    def test_template_is_never_touched(self):
        plan = plan_sync(self._rows('h_dummy', 'H1'), {'H_Dummy': 0})
        self.assertEqual([r['mark'] for r in plan['create']], ['H1'])
        self.assertEqual(plan['delete'], [])
        self.assertIn('template', plan['warnings'][0])

    def test_names_match_without_case_and_keep_the_revit_name(self):
        plan = plan_sync(self._rows('h1'), {'H_Dummy': 0, 'H1': 0})
        self.assertEqual(plan['create'], [])
        self.assertEqual(plan['update'][0][0], 'H1')
        self.assertEqual(plan['delete'], [])

    def test_custom_template_name(self):
        plan = plan_sync(self._rows('H1'), {'Base': 0, 'H_Dummy': 0}, template='Base')
        self.assertEqual(plan['delete'], ['H_Dummy'])

    def test_summary_counts(self):
        plan = plan_sync(self._rows('H1', 'H2'), {'H_Dummy': 0, 'H1': 0, 'H9': 0, 'H8': 1})
        self.assertEqual(plan_summary(plan),
                         '1 new, 1 updated, 1 to delete, 1 kept (placed, not in sheet)')


class ValueParsingTest(unittest.TestCase):

    def test_number_value(self):
        self.assertEqual(number_value('1,430'), 1430.0)
        self.assertEqual(number_value(' 2.5 '), 2.5)
        self.assertIsNone(number_value('--'))
        self.assertIsNone(number_value(''))

    def test_integer_value(self):
        self.assertEqual(integer_value('Yes'), 1)
        self.assertEqual(integer_value('x'), 1)
        self.assertEqual(integer_value('no'), 0)
        self.assertEqual(integer_value(''), 0)
        self.assertEqual(integer_value('12'), 12)
        self.assertEqual(integer_value('12.0'), 12)
        self.assertIsNone(integer_value('1.5'))
        self.assertIsNone(integer_value('maybe'))

    def test_natural_key(self):
        self.assertEqual(sorted(['H10', 'H2', 'h1'], key=natural_key), ['h1', 'H2', 'H10'])


if __name__ == '__main__':
    unittest.main()
