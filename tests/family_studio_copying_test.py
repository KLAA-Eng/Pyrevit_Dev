"""Tests for the host-independent copy order and rules (FSP-006 stage 4)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))

from family_studio.copying import (  # noqa: E402
    CopiedView, TabCloser, copy_items, undo_name)
from family_studio.models import (  # noqa: E402
    DRAFTING_VIEW, FAMILY, LEGEND, SCHEDULE, SHEET, SOURCE_RVT, LibraryItem)

LIB = 'L:\\Lib\\Steel.rvt'


def item(kind, name, identity=None, source=LIB):
    return LibraryItem(kind, name, source, SOURCE_RVT,
                       identity=identity or name)


class FakeHost(object):
    def __init__(self, sheets=None, failing=(), fail_phase=None,
                 failing_sheets=()):
        self.sheets = sheets or {}
        self.failing = set(failing)
        self.failing_sheets = set(failing_sheets)
        self.fail_phase = fail_phase
        self.calls = []
        self.copies = []
        self.next_id = 0

    def _id(self):
        self.next_id += 1
        return self.next_id

    def start(self, name):
        self.calls.append(('start', name))

    def begin_phase(self, name):
        self.calls.append(('begin', name))
        self.phase = name

    def end_phase(self):
        self.calls.append(('end', self.phase))
        if self.phase == self.fail_phase:
            raise RuntimeError('Revit did not commit ({})'.format(self.phase))

    def finish(self):
        self.calls.append(('finish',))

    def roll_back(self):
        self.calls.append(('roll_back',))

    def copy_view(self, source_path, identity):
        self.copies.append(identity)
        if identity in self.failing:
            raise RuntimeError('cannot copy {}\nmore detail'.format(identity))
        return CopiedView(self._id(), identity + ' copy1', renamed=True,
                          notes=['note for ' + identity]
                          if identity == 'noted' else [])

    def sheet_views(self, sheet):
        return list(self.sheets.get(sheet.identity, []))

    def assemble_sheet(self, sheet, view_ids):
        self.calls.append(('assemble', sheet.identity, dict(view_ids)))
        if sheet.identity in self.failing_sheets:
            raise RuntimeError('sheet failed')
        return CopiedView(self._id(), 'S1 - ' + sheet.name)


class CopyItemsTests(unittest.TestCase):
    def test_views_commit_before_sheets_in_one_group(self):
        host = FakeHost(sheets={'S1': ['A']})
        items = [item(SHEET, 'Plan', 'S1'), item(DRAFTING_VIEW, 'B')]

        report = copy_items(items, host)

        self.assertEqual([c[0] for c in host.calls],
                         ['start', 'begin', 'end', 'begin', 'assemble', 'end',
                          'finish'])
        self.assertEqual(host.calls[0], ('start', 'Insert 2 items'))
        self.assertEqual(host.copies, ['B', 'A'])
        self.assertEqual([r.ok for r in report.results], [True, True])
        self.assertEqual(len(report.created_ids), 3)
        self.assertEqual(report.message, 'Inserted 2 items; 1 renamed.')

    def test_no_sheet_phase_without_sheets(self):
        host = FakeHost()

        copy_items([item(LEGEND, 'L'), item(SCHEDULE, 'Sch')], host)

        self.assertEqual([c for c in host.calls if c[0] == 'begin'],
                         [('begin', 'Copy views')])

    def test_a_view_on_a_picked_sheet_is_copied_once(self):
        host = FakeHost(sheets={'S1': ['A', 'Sch'], 'S2': ['A']})
        items = [item(DRAFTING_VIEW, 'A'), item(SHEET, 'One', 'S1'),
                 item(SHEET, 'Two', 'S2')]

        report = copy_items(items, host)

        self.assertEqual(host.copies, ['A', 'Sch'])
        self.assertEqual([r.reused_views for r in report.results], [0, 1, 1])
        assembled = [c for c in host.calls if c[0] == 'assemble']
        self.assertEqual(assembled[0][2]['A'], assembled[1][2]['A'])

    def test_views_of_different_libraries_are_kept_apart(self):
        host = FakeHost()
        items = [item(DRAFTING_VIEW, 'A'),
                 item(DRAFTING_VIEW, 'A', source='L:\\Lib\\Wood.rvt')]

        report = copy_items(items, host)

        self.assertEqual(host.copies, ['A', 'A'])
        self.assertEqual(len(report.created_ids), 2)

    def test_a_failed_item_is_reported_and_the_rest_kept(self):
        host = FakeHost(failing=['Bad'])

        report = copy_items([item(DRAFTING_VIEW, 'Good'),
                             item(DRAFTING_VIEW, 'Bad')], host)

        self.assertEqual(host.calls[-1], ('finish',))
        self.assertEqual(report.failed[0].error, 'cannot copy Bad')
        self.assertEqual(report.message,
                         'Inserted 1 item; 1 renamed; 1 not inserted.')

    def test_a_sheet_is_assembled_without_a_view_that_failed(self):
        host = FakeHost(sheets={'S1': ['A', 'Bad']}, failing=['Bad'])

        report = copy_items([item(SHEET, 'One', 'S1')], host)

        result = report.results[0]
        self.assertTrue(result.ok)
        self.assertIn('cannot copy Bad', result.notes[0])
        self.assertEqual(list([c for c in host.calls
                               if c[0] == 'assemble'][0][2]), ['A'])

    def test_a_failed_sheet_does_not_undo_the_others(self):
        host = FakeHost(sheets={'S1': [], 'S2': []}, failing_sheets=['S1'])

        report = copy_items([item(SHEET, 'One', 'S1'),
                             item(SHEET, 'Two', 'S2')], host)

        self.assertEqual([r.ok for r in report.results], [False, True])
        self.assertEqual(report.results[0].error, 'sheet failed')
        self.assertFalse(report.rolled_back)

    def test_a_phase_that_does_not_commit_rolls_back_everything(self):
        host = FakeHost(sheets={'S1': ['A']}, fail_phase='Assemble sheets')

        report = copy_items([item(DRAFTING_VIEW, 'B'),
                             item(SHEET, 'One', 'S1')], host)

        self.assertEqual(host.calls[-1], ('roll_back',))
        self.assertTrue(report.rolled_back)
        self.assertEqual(report.created_ids, [])
        self.assertEqual([r.ok for r in report.results], [False, False])
        self.assertIn('Nothing was inserted', report.message)
        self.assertIn('did not commit', report.message)

    def test_when_nothing_copies_the_group_is_rolled_back(self):
        host = FakeHost(failing=['Bad'])

        report = copy_items([item(DRAFTING_VIEW, 'Bad')], host)

        self.assertEqual(host.calls[-1], ('roll_back',))
        self.assertTrue(report.rolled_back)

    def test_families_are_not_inserted(self):
        host = FakeHost()

        report = copy_items([item(FAMILY, 'W Shapes')], host)

        self.assertEqual(host.calls, [])
        self.assertIn('loaded', report.results[0].error)

    def test_notes_and_dict(self):
        report = copy_items([item(DRAFTING_VIEW, 'noted')], FakeHost())

        data = report.to_dict()
        self.assertEqual(data['results'][0]['notes'], ['note for noted'])
        self.assertEqual(data['created'], 1)

    def test_undo_names(self):
        self.assertEqual(undo_name([item(LEGEND, 'Wall Legend')]),
                         'Insert Wall Legend')


class TabCloserTests(unittest.TestCase):
    def test_closes_imported_tabs_and_leaves_an_active_one_by_request(self):
        closer = TabCloser(created_ids=[10, 11], open_before_ids=[1, 2])

        self.assertEqual(closer.tick([1, 2], 1), ([], None))
        close, switch = closer.tick([1, 2, 10, 11], 11)
        self.assertEqual((close, switch), ([10], 1))
        # Asked once only.
        self.assertEqual(closer.tick([1, 2, 11], 11), ([], None))
        self.assertEqual(closer.tick([1, 2, 11], 1), ([11], None))

    def test_finishes_after_settling(self):
        closer = TabCloser([10], [1], settle_ticks=2)
        closer.tick([1, 10], 1)
        for _ in range(2):
            self.assertFalse(closer.done)
            closer.tick([1], 1)
        self.assertTrue(closer.done)

    def test_gives_up_after_max_ticks(self):
        closer = TabCloser([10], [1], max_ticks=3)
        for _ in range(3):
            closer.tick([1], 1)
        self.assertTrue(closer.done)

    def test_a_view_open_before_is_never_closed(self):
        closer = TabCloser([10], [10, 1])
        self.assertEqual(closer.tick([10, 1], 1), ([], None))


if __name__ == '__main__':
    unittest.main()
