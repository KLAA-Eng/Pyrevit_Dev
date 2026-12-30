"""Tests for the Family Studio window model and work queue (FSP-007)."""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))

from family_studio import window_model as wm  # noqa: E402
from family_studio.dispatch import WorkQueue  # noqa: E402
from family_studio.models import (  # noqa: E402
    DRAFTING_VIEW, FAMILY, LEGEND, SCHEDULE, SHEET, SOURCE_RFA, SOURCE_RVT,
    LibraryItem)
from family_studio.refresh import (  # noqa: E402
    OPENED_UPGRADED_COPY, STAGE_DETAILS, STAGE_FAMILIES, STAGE_LIBRARIES,
    STAGE_SCAN, LibraryOutcome, RefreshReport)
from family_studio.scanner import ScanResult  # noqa: E402
from family_studio.user_store import UserDataStore  # noqa: E402

LIB = 'L:\\Lib\\Steel 2026.rvt'
OLD = 'L:\\Lib\\Wood 2024.rvt'


def family(name, category='Structural Framing', types=('A', 'B'),
           version=2026):
    return LibraryItem(FAMILY, name, 'L:\\Lib\\{}.rfa'.format(name),
                       SOURCE_RFA, category=category, type_names=types,
                       saved_version=version,
                       parameters={'Height': '1\'-0"', 'Notes': ''})


def view(kind, name, source=LIB, version=2026):
    return LibraryItem(kind, name, source, SOURCE_RVT, identity=name,
                       saved_version=version)


def catalog():
    return [family('W Shapes'), family('C Shapes'),
            family('Strap', 'Detail Items', ('CS16',)),
            family('Old Bolt', 'Detail Items', version=2024),
            view(DRAFTING_VIEW, 'Typical Wall'),
            view(LEGEND, 'Wall Legend'),
            view(SCHEDULE, 'Beam Schedule'),
            view(SHEET, 'S1 - Plan', source=OLD, version=2024)]


class ModelTests(unittest.TestCase):
    def setUp(self):
        self.model = wm.FamilyStudioModel()
        self.model.set_items(catalog(), folder='L:\\Lib',
                             running_version=2026)

    def names(self):
        return [row.Name for row in self.model.shown]

    def test_families_mode_shows_families_only(self):
        self.assertEqual(sorted(self.names()),
                         ['C Shapes', 'Old Bolt', 'Strap', 'W Shapes'])
        self.assertEqual(self.model.summary, '4 of 4 families shown.')

    def test_views_mode_and_back_clears_the_category_and_selection(self):
        self.model.category = 'Detail Items'
        self.model.select(self.model.shown[0].key)
        self.model.set_mode(wm.MODE_VIEWS)

        self.assertEqual(sorted(self.names()),
                         ['Beam Schedule', 'S1 - Plan', 'Typical Wall',
                          'Wall Legend'])
        self.assertIsNone(self.model.category)
        self.assertIsNone(self.model.selected)
        self.assertIn('views and sheets', self.model.summary)
        with self.assertRaises(ValueError):
            self.model.set_mode('other')

    def test_search_text_and_filters(self):
        self.model.text = 'shapes'
        self.model.search()
        self.assertEqual(sorted(self.names()), ['C Shapes', 'W Shapes'])

        self.model.clear_filters()
        self.model.category = 'Detail Items'
        self.model.search()
        self.assertEqual(sorted(self.names()), ['Old Bolt', 'Strap'])

        self.model.clear_filters()
        self.model.version = 2024
        self.model.search()
        self.assertEqual(self.names(), ['Old Bolt'])

    def test_filter_choices_have_counts_and_an_all_entry(self):
        choices = self.model.choices('category')
        self.assertEqual([c.label for c in choices],
                         ['All categories', 'Detail Items (2)',
                          'Structural Framing (2)'])
        self.assertIsNone(choices[0].value)
        self.model.set_mode(wm.MODE_VIEWS)
        files = [c.label for c in self.model.choices('source')]
        self.assertEqual(files, ['All files', 'Steel 2026.rvt (3)',
                                 'Wood 2024.rvt (1)'])

    def test_rows_describe_items_and_versions(self):
        rows = dict((row.Name, row) for row in self.model.shown)
        self.assertEqual(rows['W Shapes'].Detail,
                         'Family | Structural Framing | 2 types')
        self.assertEqual((rows['W Shapes'].Status,
                          rows['W Shapes'].StatusText), ('Ready', 'Ready'))
        self.assertEqual((rows['Old Bolt'].Status,
                          rows['Old Bolt'].StatusText),
                         ('Warning', 'Older (2024)'))
        self.assertEqual(rows['Strap'].Detail,
                         'Family | Detail Items | 1 type')

    def test_search_hits_explain_the_match(self):
        self.model.text = 'cs16'
        self.model.search()
        self.assertIn('type: CS16', self.model.shown[0].Detail)

    def test_checks_survive_filtering_and_check_all_affects_shown_rows(self):
        rows = dict((row.Name, row) for row in self.model.shown)
        self.model.set_checked(rows['Strap'].key, True)
        self.model.text = 'shapes'
        self.model.search()
        self.model.check_all_shown()

        self.assertEqual([i.name for i in self.model.checked_items()],
                         ['C Shapes', 'Strap', 'W Shapes'])
        self.model.clear_filters()
        self.assertTrue(rows['Strap'].IsChecked)
        self.assertIn('3 checked', self.model.summary)

    def test_checks_are_kept_per_mode(self):
        self.model.check_all_shown()
        self.model.set_mode(wm.MODE_VIEWS)
        self.assertEqual(self.model.checked_items(), [])
        self.model.set_mode(wm.MODE_FAMILIES)
        self.assertEqual(len(self.model.checked_items()), 4)

    def test_checks_survive_a_refresh_of_the_same_items(self):
        self.model.check_all_shown()
        self.model.set_items(catalog()[:2], running_version=2026)
        self.assertEqual(len(self.model.checked_items()), 2)

    def test_double_click_only_selects_for_preview(self):
        key = self.model.shown[0].key
        self.assertEqual(self.model.double_click(key), 'preview')
        self.assertEqual(self.model.selected.key, key)
        self.assertIsNone(self.model.double_click('missing'))

    def test_family_actions(self):
        self.assertFalse(self.model.actions()['load'])
        strap = [r for r in self.model.shown if r.Name == 'Strap'][0]
        self.model.select(strap.key)
        actions = self.model.actions()
        self.assertTrue(actions['load'] and actions['place'])
        self.assertEqual(actions['load_caption'], 'Load')
        self.assertFalse(actions['insert'])

        self.model.check_all_shown()
        actions = self.model.actions()
        self.assertEqual(actions['load_caption'], 'Load 4 Checked')
        self.assertFalse(actions['place'])  # place one selected family only
        self.assertEqual(len(self.model.targets()), 4)

    def test_view_actions_use_checked_items_then_the_selection(self):
        self.model.set_mode(wm.MODE_VIEWS)
        legend = [r for r in self.model.shown if r.Name == 'Wall Legend'][0]
        self.model.select(legend.key)
        self.assertEqual(self.model.actions()['insert_caption'], 'Insert')
        self.assertEqual([i.name for i in self.model.targets()],
                         ['Wall Legend'])
        self.model.check_all_shown()
        self.assertEqual(self.model.actions()['insert_caption'],
                         'Insert 4 Checked')

    def test_newer_items_cannot_be_used(self):
        model = wm.FamilyStudioModel()
        model.set_items([family('Future', version=2027)],
                        running_version=2026)
        model.select(model.shown[0].key)
        self.assertEqual(model.shown[0].Status, 'Blocked')
        self.assertFalse(model.actions()['load'])

    def test_detail_lines(self):
        self.assertEqual(self.model.detail_lines(), '')
        w = [r for r in self.model.shown if r.Name == 'W Shapes'][0]
        self.model.select(w.key)
        text = self.model.detail_lines()
        self.assertIn('Family in W Shapes.rfa', text)
        self.assertIn('Category: Structural Framing', text)
        self.assertIn('  Height: 1\'-0"', text)
        self.assertIn('  Notes', text)
        self.assertTrue(text.endswith('W Shapes.rfa'))

    def test_empty_model_summary_and_folder_label(self):
        model = wm.FamilyStudioModel()
        self.assertIn('Choose a library folder', model.summary)
        self.assertEqual(model.folder_label, 'No library folder chosen')
        self.assertEqual(self.model.folder_label, 'L:\\Lib')


class FavoriteTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix='fs_wm_')
        self.store = UserDataStore(os.path.join(self.folder, 'u.json'))
        self.store.load()

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def test_favorites_toggle_and_filter(self):
        model = wm.FamilyStudioModel(self.store)
        model.set_items(catalog(), running_version=2026)
        self.assertIsNone(model.toggle_favorite())
        strap = [r for r in model.shown if r.Name == 'Strap'][0]
        model.select(strap.key)

        self.assertTrue(model.toggle_favorite())
        model.favorites_only = True
        model.search()
        self.assertEqual([r.Name for r in model.shown], ['Strap'])
        self.assertTrue(model.shown[0].Favorite)
        self.assertTrue(os.path.exists(os.path.join(self.folder, 'u.json')))


class TextTests(unittest.TestCase):
    def test_progress_names_the_file_in_use(self):
        self.assertEqual(wm.progress_text(STAGE_SCAN, 0, 0, 'Lib'),
                         'Scanning Lib...')
        self.assertEqual(wm.progress_text(STAGE_LIBRARIES, 1, 4,
                                          'Steel 2026'),
                         'Opening library 2 of 4: Steel 2026.rvt')
        self.assertIn('(1 of 9): W Shapes',
                      wm.progress_text(STAGE_FAMILIES, 0, 9, 'W Shapes'))
        self.assertIn('details (3 of 3)',
                      wm.progress_text(STAGE_DETAILS, 2, 3, 'X'))

    def test_refresh_summary(self):
        report = RefreshReport('L:\\Lib')
        report.scan = ScanResult([object()] * 5, [], 0, False)
        report.seconds = 8.2
        newer = LibraryOutcome('L:\\Lib\\Future.rvt', 2027, 'newer')
        newer.skip_reason = 'saved in a newer Revit (2027)'
        upgraded = LibraryOutcome(OLD, 2024, 'older')
        upgraded.opened_from = OPENED_UPGRADED_COPY
        report.libraries = [newer, upgraded]

        text = wm.refresh_summary(report, 1066)

        self.assertTrue(text.startswith('1,066 items from 5 files in 8.2 s.'))
        self.assertIn('Future.rvt was not opened: saved in a newer', text)
        self.assertIn('1 older library opened from an upgraded copy.', text)

    def test_refresh_summary_when_stopped(self):
        report = RefreshReport('L:\\Lib')
        report.cancelled = True
        self.assertIn('stopped', wm.refresh_summary(report, 3))

    def test_version_status(self):
        self.assertEqual(wm.version_status(None, 2026), ('Ready', 'Ready'))
        self.assertEqual(wm.version_status(2027, 2026)[0], 'Blocked')


class WorkQueueTests(unittest.TestCase):
    def setUp(self):
        self.raised = []
        self.queue = WorkQueue(lambda: self.raised.append(1))

    def test_runs_in_order_and_reports_results(self):
        done = []
        self.queue.submit('a', lambda app: app + 1,
                          lambda result, error: done.append((result, error)))
        self.queue.submit('b', lambda app: app * 2,
                          lambda result, error: done.append((result, error)))
        self.assertTrue(self.queue.busy)
        self.assertEqual(self.queue.pending_names, ['a', 'b'])
        self.assertEqual(len(self.raised), 2)

        self.queue.run_next(10)
        self.queue.run_next(10)

        self.assertEqual(done, [(11, None), (20, None)])
        self.assertFalse(self.queue.busy)
        self.assertIsNone(self.queue.run_next(10))

    def test_errors_go_to_done_and_do_not_stop_the_queue(self):
        done = []

        def fail(app):
            raise RuntimeError('no document')

        self.queue.submit('fail', fail,
                          lambda result, error: done.append(str(error)))
        self.queue.submit('ok', lambda app: 'fine',
                          lambda result, error: done.append(result))
        self.queue.run_next(None)
        self.queue.run_next(None)
        self.assertEqual(done, ['no document', 'fine'])

    def test_busy_while_running(self):
        seen = []
        self.queue.submit('a', lambda app: seen.append(self.queue.busy))
        self.queue.run_next(None)
        self.assertEqual(seen, [True])

    def test_a_failing_callback_is_contained(self):
        def bad_done(result, error):
            raise RuntimeError('window closed')

        self.queue.submit('a', lambda app: 1, bad_done)
        self.queue.run_next(None)
        self.assertFalse(self.queue.busy)

    def test_close_drops_work_and_refuses_more(self):
        self.queue.submit('a', lambda app: 1)
        self.assertEqual(self.queue.close(), 1)
        self.assertFalse(self.queue.submit('b', lambda app: 1))
        self.assertFalse(self.queue.busy)

    def test_finish_runs_one_last_item_then_closes(self):
        ran = []
        self.queue.submit('a', lambda app: ran.append('a'))
        self.queue.finish('cleanup', lambda app: ran.append('cleanup'))
        self.assertFalse(self.queue.submit('b', lambda app: 1))
        self.queue.run_next(None)
        self.assertEqual(ran, ['cleanup'])
        self.assertFalse(self.queue.busy)


class SettingsTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix='fs_ws_')
        self.path = os.path.join(self.folder, 'sub', 'window_settings.json')

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def test_last_folder_round_trip_with_non_ascii_text(self):
        settings = wm.WindowSettings(self.path).load()
        self.assertEqual(settings.last_folder, '')
        settings.last_folder = u'L:\\Bibliothek \u00b0'
        self.assertTrue(settings.save())
        self.assertEqual(wm.WindowSettings(self.path).load().last_folder,
                         u'L:\\Bibliothek \u00b0')

    def test_unreadable_file_gives_defaults(self):
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, 'w') as handle:
            handle.write('not json')
        self.assertEqual(wm.WindowSettings(self.path).load().last_folder, '')

    def test_default_path_is_beside_the_user_data(self):
        self.assertTrue(wm.WindowSettings().path.endswith(
            'window_settings.json'))


class DuplicateDetailTests(unittest.TestCase):
    def test_only_real_duplicates_are_labelled(self):
        from family_studio.scanner import DuplicateInfo
        items = [family('W Shapes'), family('C Shapes')]
        unique = DuplicateInfo()
        copied = DuplicateInfo(exact_copy_count=2)
        model = wm.FamilyStudioModel()
        model.set_items(items, {items[0].source_path: unique,
                                items[1].source_path: copied},
                        running_version=2026)
        rows = dict((row.Name, row) for row in model.shown)
        self.assertNotIn('Unique', rows['W Shapes'].Detail)
        self.assertIn('Exact copy', rows['C Shapes'].Detail)


if __name__ == '__main__':
    unittest.main()
