"""Tests for the host-independent preview pieces (FSP-006 stage 2)."""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))

from family_studio import previews, refresh  # noqa: E402
from family_studio.catalog import SessionCatalog  # noqa: E402
from family_studio.details_cache import FamilyDetailsCache  # noqa: E402
from family_studio.previews import (  # noqa: E402
    DocumentPool, Preview, PreviewStore, ScheduleTable,
    family_preview_blocker)
from family_studio.scanner import RVT, ScanFile, ScanResult  # noqa: E402
from family_studio.upgrade_cache import UpgradeCache  # noqa: E402


class ScheduleTableTests(unittest.TestCase):
    def test_summary_and_shape(self):
        table = ScheduleTable([['BEAM SCHEDULE'], ['MARK', 'SIZE', 'NOTE']],
                              [['B1', 'W12X26', ''], ['B2', 'W14X22', '']], 2)

        self.assertFalse(table.truncated)
        self.assertEqual(table.column_count, 3)
        self.assertEqual(table.summary, '2 rows')

    def test_truncated_table_says_how_much_is_shown(self):
        table = ScheduleTable([], [['B{}'.format(n)] for n in range(30)], 120)

        self.assertTrue(table.truncated)
        self.assertEqual(table.summary, 'Showing 30 of 120 rows')

    def test_header_only_tables_say_so(self):
        table = ScheduleTable([['CRITERIA'], ['Wind', '115']], [], 0)

        self.assertFalse(table.truncated)
        self.assertEqual(table.summary, '2 header rows, no data rows')

    def test_a_cut_header_is_reported(self):
        table = ScheduleTable([['a']] * 80, [], 0, header_total=95)

        self.assertTrue(table.truncated)
        self.assertEqual(table.summary,
                         'Showing the first 80 of 95 header rows')

    def test_layout_spans_merged_cells_and_skips_covered_ones(self):
        header = [['STRUCTURAL DESIGN CRITERIA', '', ''],
                  ['Wind Speed', 'Vult', 'Vasd'],
                  ['Notes', '', '']]
        merges = [(previews.HEADER, 0, 0, 1, 3),
                  (previews.HEADER, 1, 0, 2, 1),
                  (previews.BODY, 0, 0, 1, 2)]
        table = ScheduleTable(header, [], 0, merges=merges)

        rows = table.layout(previews.HEADER)

        self.assertEqual([(c.text, c.row_span, c.column_span)
                          for c in rows[0]],
                         [('STRUCTURAL DESIGN CRITERIA', 1, 3)])
        self.assertEqual([(c.text, c.row_span) for c in rows[1]],
                         [('Wind Speed', 2), ('Vult', 1), ('Vasd', 1)])
        self.assertEqual([c.text for c in rows[2]], ['', ''])
        self.assertEqual(table.layout(previews.BODY), [])
        self.assertEqual(table.column_count, 3)

    def test_positioned_cells_skip_columns_covered_from_above(self):
        header = [['Wind', 'Vult', 'Vasd'], ['', '20', '50']]
        table = ScheduleTable(header, [], 0,
                              merges=[(previews.HEADER, 0, 0, 2, 1)])

        placed = [(r, c, cell.text) for r, c, cell
                  in table.positioned(previews.HEADER)]

        self.assertEqual(placed, [(0, 0, 'Wind'), (0, 1, 'Vult'),
                                  (0, 2, 'Vasd'), (1, 1, '20'),
                                  (1, 2, '50')])

    def test_layout_clips_spans_to_the_shown_rows(self):
        table = ScheduleTable([['a', 'b'], ['c', 'd']], [], 0,
                              header_total=5,
                              merges=[(previews.HEADER, 1, 1, 4, 3)])

        cell = table.layout(previews.HEADER)[1][1]

        self.assertEqual((cell.row_span, cell.column_span), (1, 1))

    def test_single_row_and_empty_tables(self):
        self.assertEqual(ScheduleTable([], [['B1']], 1).summary, '1 row')
        empty = ScheduleTable([], [], 0)
        self.assertEqual((empty.column_count, empty.summary), (0, '0 rows'))


class PreviewTests(unittest.TestCase):
    def test_constructors(self):
        self.assertEqual(Preview.image('a.png').kind, previews.IMAGE)
        self.assertEqual(Preview.of_table(ScheduleTable([], [], 0)).kind,
                         previews.TABLE)
        missing = Preview.none('Tags need a host element to display.')
        self.assertEqual((missing.kind, missing.text),
                         (previews.NONE, 'No preview is available'))
        self.assertEqual(Preview.image('a.png').text, '')


class FamilyPreviewRuleTests(unittest.TestCase):
    def test_view_based_and_curve_based_detail_families_preview(self):
        self.assertEqual(family_preview_blocker(False, 'ViewBased'), '')
        self.assertEqual(family_preview_blocker(False, 'CurveBasedDetail'), '')

    def test_tags_and_other_placements_explain_why_not(self):
        self.assertIn('host', family_preview_blocker(True, 'ViewBased'))
        self.assertIn('OneLevelBased',
                      family_preview_blocker(False, 'OneLevelBased'))
        self.assertIn('unknown', family_preview_blocker(False, ''))


class RecordingDocuments(object):
    def __init__(self):
        self.opened = []
        self.closed = []

    def open(self, path, is_workshared):
        self.opened.append((path, is_workshared))
        return {'path': path}

    def close(self, document):
        self.closed.append(document['path'])


class DocumentPoolTests(unittest.TestCase):
    def setUp(self):
        self.docs = RecordingDocuments()
        self.pool = DocumentPool(self.docs.open, self.docs.close, limit=2)

    def test_adopted_documents_are_reused_without_opening(self):
        document = {'path': 'L:\\A.rvt'}
        self.pool.adopt('L:\\A.rvt', document, 'L:\\A.rvt')

        self.assertIs(self.pool.get('l:\\a.RVT'), document)
        self.assertEqual(self.docs.opened, [])
        self.assertIn('L:\\A.rvt', self.pool)

    def test_least_recently_used_is_closed_beyond_the_limit(self):
        for name in ('A', 'B'):
            self.pool.adopt('L:\\' + name, {'path': name}, 'L:\\' + name)
        self.pool.get('L:\\A')
        self.pool.adopt('L:\\C', {'path': 'C'}, 'L:\\C')

        self.assertEqual(self.docs.closed, ['B'])
        self.assertEqual(self.pool.open_keys, ['l:\\a', 'l:\\c'])

    def test_a_closed_document_is_reopened_with_its_arguments(self):
        self.pool.adopt('L:\\Old.rvt', {'path': 'old'}, 'C:\\copy.rvt', True)
        self.pool.adopt('L:\\B', {'path': 'B'}, 'L:\\B')
        self.pool.adopt('L:\\C', {'path': 'C'}, 'L:\\C')

        document = self.pool.get('L:\\Old.rvt')

        self.assertEqual(self.docs.opened, [('C:\\copy.rvt', True)])
        self.assertEqual(document['path'], 'C:\\copy.rvt')
        self.assertEqual(self.docs.closed, ['old', 'B'])

    def test_unknown_library_raises(self):
        with self.assertRaises(KeyError):
            self.pool.get('L:\\Never.rvt')

    def test_adopting_again_closes_the_replaced_document(self):
        self.pool.adopt('L:\\A', {'path': 'first'}, 'L:\\A')
        self.pool.adopt('L:\\A', {'path': 'second'}, 'L:\\A')

        self.assertEqual(self.docs.closed, ['first'])
        self.assertEqual(self.pool.get('L:\\A')['path'], 'second')

    def test_close_all(self):
        self.pool.adopt('L:\\A', {'path': 'A'}, 'L:\\A')
        self.pool.adopt('L:\\B', {'path': 'B'}, 'L:\\B')

        self.assertEqual(self.pool.close_all(), 2)
        self.assertEqual(sorted(self.docs.closed), ['A', 'B'])
        self.assertEqual(self.pool.open_keys, [])
        # Still known, so it can be reopened later.
        self.pool.get('L:\\A')
        self.assertEqual(self.docs.opened, [('L:\\A', False)])

    def test_close_errors_are_ignored(self):
        def failing_close(document):
            raise RuntimeError('already closed')

        pool = DocumentPool(self.docs.open, failing_close, limit=1)
        pool.adopt('L:\\A', {'path': 'A'}, 'L:\\A')
        pool.adopt('L:\\B', {'path': 'B'}, 'L:\\B')

        self.assertEqual(pool.open_keys, ['l:\\b'])

    def test_limit_must_allow_one_document(self):
        with self.assertRaises(ValueError):
            DocumentPool(self.docs.open, self.docs.close, limit=0)


class PreviewStoreTests(unittest.TestCase):
    def setUp(self):
        self.root = os.path.join(tempfile.mkdtemp(prefix='fs_prev_'), 's')
        self.store = PreviewStore(self.root)

    def tearDown(self):
        shutil.rmtree(os.path.dirname(self.root), ignore_errors=True)

    def test_each_export_gets_an_empty_folder(self):
        first = self.store.new_export_folder()
        second = self.store.new_export_folder()

        self.assertNotEqual(first, second)
        self.assertEqual(os.listdir(first), [])
        self.assertIsNone(PreviewStore.exported_image(first))

    def test_exported_image_is_the_png_in_the_folder(self):
        folder = self.store.new_export_folder()
        for name in ('preview - Drafting View - DETAIL A.png', 'log.txt'):
            with open(os.path.join(folder, name), 'w') as handle:
                handle.write('x')

        self.assertTrue(PreviewStore.exported_image(folder).endswith(
            'DETAIL A.png'))

    def test_previews_are_remembered_and_cleared(self):
        preview = Preview.none('reason')
        self.store.remember('key', preview)
        self.store.new_export_folder()

        self.assertIs(self.store.get('key'), preview)
        self.store.clear()
        self.assertIsNone(self.store.get('key'))
        self.assertFalse(os.path.exists(self.root))

    def test_default_root_is_a_new_temporary_folder(self):
        store = PreviewStore()
        try:
            self.assertTrue(os.path.isdir(store.root))
            self.assertIn('KLCode_FamilyStudio_', store.root)
        finally:
            store.clear()


class RefreshPoolTests(unittest.TestCase):
    """Refresh hands successfully read libraries to the pool."""

    class Host(object):
        running_version = 2026

        def __init__(self, versions):
            self.versions = versions
            self.closed = []

        def read_saved_version(self, path):
            return self.versions.get(path, (2026, False))

        def confirm_older(self, message):
            return True

        def open_library(self, path, is_workshared):
            return {'path': path}

        def extract_items(self, document, path, saved_version):
            return []

        def save_upgraded_copy(self, document, copy_path):
            with open(copy_path, 'w') as handle:
                handle.write('copy')

        def close_library(self, document):
            self.closed.append(document['path'])

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix='fs_pool_')

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def run_refresh(self, host, files, pool):
        def scan(folder, should_cancel=None):
            return ScanResult(files, [], 0, False)
        cache = FamilyDetailsCache(os.path.join(self.folder, 'd.json')).load()
        return refresh.refresh(
            'L:\\Lib', host, SessionCatalog(), cache,
            upgrade_cache=UpgradeCache(os.path.join(self.folder, 'up')),
            scan=scan, documents=pool)

    def test_libraries_stay_open_in_the_pool(self):
        host = self.Host({})
        pool = DocumentPool(host.open_library, host.close_library)
        files = [ScanFile('L:\\Lib\\A.rvt', RVT, 'A', 1, 1.0)]

        self.run_refresh(host, files, pool)

        self.assertEqual(host.closed, [])
        self.assertEqual(pool.get('L:\\Lib\\A.rvt'), {'path': 'L:\\Lib\\A.rvt'})

    def test_an_upgraded_library_reopens_from_its_copy(self):
        host = self.Host({'L:\\Lib\\Old.rvt': (2024, False)})
        pool = DocumentPool(host.open_library, host.close_library, limit=1)
        files = [ScanFile('L:\\Lib\\Old.rvt', RVT, 'Old', 1, 1.0),
                 ScanFile('L:\\Lib\\New.rvt', RVT, 'New', 2, 1.0)]

        self.run_refresh(host, files, pool)
        document = pool.get('L:\\Lib\\Old.rvt')

        self.assertTrue(document['path'].endswith('_2026.rvt'))
        self.assertEqual(host.closed, ['L:\\Lib\\Old.rvt', 'L:\\Lib\\New.rvt'])


if __name__ == '__main__':
    unittest.main()
