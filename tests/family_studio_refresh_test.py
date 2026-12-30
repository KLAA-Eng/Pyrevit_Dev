"""Tests for Refresh Library and the upgraded-copy cache (FSP-006).

A fake host stands in for Revit, so these tests cover every decision the
refresh makes: version gating, upgraded copies, cached family details, type
catalogs, failures, and cancel.
"""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))

from family_studio import refresh  # noqa: E402
from family_studio.catalog import SessionCatalog  # noqa: E402
from family_studio.details_cache import FamilyDetailsCache  # noqa: E402
from family_studio.models import (  # noqa: E402
    DRAFTING_VIEW, FAMILY, SOURCE_RVT, LibraryItem)
from family_studio.part_atom import FamilyDetails, FamilyType  # noqa: E402
from family_studio.scanner import RFA, RVT, ScanFile, ScanResult  # noqa: E402
from family_studio.type_catalog import parse_catalog  # noqa: E402
from family_studio.upgrade_cache import UpgradeCache  # noqa: E402

LIB = 'L:\\Lib'


class FakeHost(object):
    running_version = 2026

    def __init__(self, versions=None, confirm=True, fail_open=(),
                 fail_save=False):
        self.versions = versions or {}
        self.confirm = confirm
        self.fail_open = set(fail_open)
        self.fail_save = fail_save
        self.calls = []

    def read_saved_version(self, path):
        self.calls.append(('version', path))
        return self.versions.get(path, (2026, False))

    def confirm_older(self, message):
        self.calls.append(('confirm', message))
        return self.confirm

    def open_library(self, path, is_workshared):
        self.calls.append(('open', path, is_workshared))
        if path in self.fail_open:
            raise RuntimeError('file is corrupt')
        return {'path': path}

    def extract_items(self, document, path, saved_version):
        self.calls.append(('extract', document['path'], path))
        return [LibraryItem(DRAFTING_VIEW, 'DETAIL A', path, SOURCE_RVT,
                            identity='uid-a', saved_version=saved_version),
                LibraryItem(DRAFTING_VIEW, 'DETAIL B', path, SOURCE_RVT,
                            identity='uid-b', saved_version=saved_version)]

    def save_upgraded_copy(self, document, copy_path):
        self.calls.append(('save copy', copy_path))
        if self.fail_save:
            raise IOError('disk full')
        with open(copy_path, 'w') as handle:
            handle.write('upgraded')

    def close_library(self, document):
        self.calls.append(('close', document['path']))

    def read_family_details(self, path):
        self.calls.append(('details', path))
        name = os.path.splitext(path.split('\\')[-1])[0]
        return FamilyDetails(name, 'Detail Items', 2026,
                             types=[FamilyType('Type 1'), FamilyType('Type 2')])

    def kinds(self):
        return [call[0] for call in self.calls]


def scan_file(name, kind=RFA, size=10, modified=100.0, catalog_path=None):
    extension = '.rfa' if kind == RFA else '.rvt'
    return ScanFile(LIB + '\\' + name + extension, kind, name, size, modified,
                    catalog_path)


def fake_scan(files, issues=None, cancelled=False):
    def run(folder, should_cancel=None):
        return ScanResult(list(files), list(issues or []), 0, cancelled)
    return run


class RefreshTestCase(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix='fs_refresh_')
        self.cache = FamilyDetailsCache(
            os.path.join(self.folder, 'details.json')).load()
        self.upgrades = UpgradeCache(os.path.join(self.folder, 'upgraded'))
        self.catalog = SessionCatalog()

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def run_refresh(self, files, host, **options):
        options.setdefault('upgrade_cache', self.upgrades)
        return refresh.refresh(LIB, host, self.catalog, self.cache,
                               scan=fake_scan(files), **options)


class FamilyListingTests(RefreshTestCase):
    def test_families_are_listed_without_reading_details(self):
        host = FakeHost()

        report = self.run_refresh([scan_file('Arrow'), scan_file('Bolt')],
                                  host)

        self.assertEqual(report.family_count, 2)
        self.assertEqual(report.families_with_details, 0)
        self.assertEqual([item.name for item in self.catalog.items(FAMILY)],
                         ['Arrow', 'Bolt'])
        self.assertNotIn('details', host.kinds())

    def test_family_versions_are_read_without_opening(self):
        host = FakeHost(versions={LIB + '\\Old.rfa': (2024, False)})

        self.run_refresh([scan_file('Old')], host)

        self.assertEqual(self.catalog.items()[0].saved_version, 2024)
        self.assertIn('older', self.catalog.version_summary()['message'])

    def test_version_reading_can_be_turned_off(self):
        host = FakeHost()

        self.run_refresh([scan_file('Arrow')], host,
                         read_family_versions=False)

        self.assertNotIn('version', host.kinds())

    def test_cached_details_are_used_at_once(self):
        file = scan_file('Bolt')
        self.cache.put(file.path, file.size, file.modified, FamilyDetails(
            'Bolt', 'Detail Items', 2025, types=[FamilyType('1/2"')]))
        host = FakeHost()

        report = self.run_refresh([file], host)

        item = self.catalog.items()[0]
        self.assertEqual((item.category, item.type_names),
                         ('Detail Items', ['1/2"']))
        self.assertEqual(report.families_with_details, 1)
        self.assertNotIn('details', host.kinds())

    def test_saved_version_never_comes_from_part_atom(self):
        # FSP-006 check: Part Atom reported the running Revit (2026) for
        # families saved in older versions.
        file = scan_file('Bolt')
        self.cache.put(file.path, file.size, file.modified, FamilyDetails(
            'Bolt', 'Detail Items', 2026))
        host = FakeHost(versions={file.path: (2024, False)})

        self.run_refresh([file], host)

        self.assertEqual(self.catalog.items()[0].saved_version, 2024)
        self.assertIn('1 older', self.catalog.version_summary()['message'])

    def test_changed_family_is_not_served_from_the_cache(self):
        file = scan_file('Bolt', size=10)
        self.cache.put(file.path, 99, file.modified,
                       FamilyDetails('Bolt', 'Detail Items'))

        self.run_refresh([file], FakeHost())

        self.assertEqual(self.catalog.items()[0].category, '')

    def test_catalog_types_are_listed_before_details(self):
        catalog_path = LIB + '\\Shapes.txt'
        file = scan_file('Shapes', catalog_path=catalog_path)

        def reader(path):
            self.assertEqual(path, catalog_path)
            return parse_catalog(u',Width##LENGTH##INCHES\nW8X10,4\nW8X18,5\n')

        refresh.refresh(LIB, FakeHost(), self.catalog, self.cache,
                        scan=fake_scan([file]), catalog_reader=reader)

        self.assertEqual(self.catalog.items()[0].type_names, ['W8X10', 'W8X18'])

    def test_unreadable_catalog_leaves_types_empty(self):
        def reader(path):
            raise IOError('locked')

        refresh.refresh(LIB, FakeHost(), self.catalog, self.cache,
                        scan=fake_scan([scan_file('Shapes',
                                                  catalog_path='x.txt')]),
                        catalog_reader=reader)

        self.assertEqual(self.catalog.items()[0].type_names, [])

    def test_missing_families_are_pruned_from_the_cache(self):
        self.cache.put(LIB + '\\Gone.rfa', 1, 1.0, FamilyDetails('Gone'))

        report = self.run_refresh([scan_file('Arrow')], FakeHost())

        self.assertEqual(report.families_pruned, 1)
        self.assertEqual(len(self.cache), 0)

    def test_refresh_clears_the_previous_catalog(self):
        self.run_refresh([scan_file('Arrow')], FakeHost())
        self.run_refresh([scan_file('Bolt')], FakeHost())

        self.assertEqual([item.name for item in self.catalog.items()], ['Bolt'])


class FamilyDetailsTests(RefreshTestCase):
    def test_fill_reads_caches_and_updates_the_item(self):
        file = scan_file('Arrow')
        host = FakeHost()
        self.run_refresh([file], host)

        item, details, from_cache = refresh.fill_family_details(
            file, host, self.catalog, self.cache)

        self.assertFalse(from_cache)
        self.assertEqual(item.type_names, ['Type 1', 'Type 2'])
        self.assertEqual(len(self.catalog), 1)
        self.assertEqual(self.catalog.items()[0].category, 'Detail Items')
        self.assertIsNotNone(self.cache.get(file.path, file.size,
                                            file.modified))

    def test_fill_keeps_the_saved_version_from_the_refresh(self):
        file = scan_file('Arrow')
        host = FakeHost(versions={file.path: (2024, False)})
        self.run_refresh([file], host)

        item, details, _ = refresh.fill_family_details(
            file, host, self.catalog, self.cache)

        self.assertEqual(details.product_version, 2026)
        self.assertEqual(item.saved_version, 2024)

    def test_fill_uses_the_cache_the_second_time(self):
        file = scan_file('Arrow')
        host = FakeHost()
        refresh.fill_family_details(file, host, self.catalog, self.cache)

        _, _, from_cache = refresh.fill_family_details(
            file, host, self.catalog, self.cache)

        self.assertTrue(from_cache)
        self.assertEqual(host.kinds().count('details'), 1)

    def test_fill_all_reads_only_uncached_families_and_reports_failures(self):
        files = [scan_file('A'), scan_file('B'), scan_file('C'),
                 scan_file('Lib', kind=RVT)]
        self.cache.put(files[0].path, 10, 100.0, FamilyDetails('A'))

        class Flaky(FakeHost):
            def read_family_details(self, path):
                if path.endswith('C.rfa'):
                    raise RuntimeError('not a family')
                return FakeHost.read_family_details(self, path)

        read, failures = refresh.fill_all_family_details(
            files, Flaky(), self.catalog, self.cache)

        self.assertEqual(read, 1)
        self.assertEqual(failures, [(LIB + '\\C.rfa', 'not a family')])


class LibraryTests(RefreshTestCase):
    def test_matching_library_is_opened_read_and_closed(self):
        host = FakeHost()

        report = self.run_refresh([scan_file('Details', RVT)], host)

        outcome = report.libraries[0]
        self.assertEqual((outcome.status, outcome.opened_from,
                          outcome.item_count), ('match', 'library', 2))
        self.assertEqual(host.kinds(), ['version', 'open', 'extract', 'close'])
        self.assertTrue(self.catalog.sources()[0].loaded)

    def test_items_keep_the_library_path_as_their_source(self):
        self.run_refresh([scan_file('Details', RVT)], FakeHost())

        self.assertEqual(self.catalog.items()[0].source_path,
                         LIB + '\\Details.rvt')

    def test_newer_library_is_blocked_without_opening(self):
        path = LIB + '\\New.rvt'
        host = FakeHost(versions={path: (2027, False)})

        report = self.run_refresh([scan_file('New', RVT)], host)

        self.assertIn('cannot open', report.libraries[0].skip_reason)
        self.assertNotIn('open', host.kinds())
        self.assertFalse(self.catalog.sources()[0].loaded)

    def test_older_library_asks_and_can_be_declined(self):
        path = LIB + '\\Old.rvt'
        host = FakeHost(versions={path: (2024, False)}, confirm=False)

        report = self.run_refresh([scan_file('Old', RVT)], host)

        self.assertIn('chose not to upgrade', report.libraries[0].skip_reason)
        self.assertEqual(host.kinds(), ['version', 'confirm'])

    def test_older_library_is_upgraded_once_then_opened_from_the_copy(self):
        path = LIB + '\\Old.rvt'
        host = FakeHost(versions={path: (2024, False)})
        file = scan_file('Old', RVT)

        first = self.run_refresh([file], host).libraries[0]
        self.assertTrue(first.upgrade_saved)
        self.assertEqual(first.opened_from, 'library')

        host.calls = []
        second = self.run_refresh([file], host).libraries[0]

        copy = self.upgrades.copy_path(path, 2026)
        self.assertEqual(second.opened_from, 'upgraded copy')
        self.assertEqual(host.kinds(), ['version', 'open', 'extract', 'close'])
        self.assertEqual(host.calls[1][1], copy)
        # Items still point at the library, not the copy.
        self.assertEqual(host.calls[2][2], path)

    def test_a_changed_older_library_is_upgraded_again(self):
        path = LIB + '\\Old.rvt'
        host = FakeHost(versions={path: (2024, False)})
        self.run_refresh([scan_file('Old', RVT, size=10)], host)

        host.calls = []
        outcome = self.run_refresh([scan_file('Old', RVT, size=11)],
                                   host).libraries[0]

        self.assertIn('confirm', host.kinds())
        self.assertTrue(outcome.upgrade_saved)

    def test_failed_copy_save_still_reads_the_library(self):
        path = LIB + '\\Old.rvt'
        host = FakeHost(versions={path: (2024, False)}, fail_save=True)

        outcome = self.run_refresh([scan_file('Old', RVT)], host).libraries[0]

        self.assertEqual(outcome.item_count, 2)
        self.assertFalse(outcome.upgrade_saved)
        self.assertIn('could not be saved', outcome.warning)

    def test_without_an_upgrade_cache_nothing_is_saved(self):
        path = LIB + '\\Old.rvt'
        host = FakeHost(versions={path: (2024, False)})

        self.run_refresh([scan_file('Old', RVT)], host, upgrade_cache=None)

        self.assertNotIn('save copy', host.kinds())

    def test_open_failure_skips_only_that_library(self):
        bad = LIB + '\\Bad.rvt'
        host = FakeHost(fail_open=[bad])

        report = self.run_refresh([scan_file('Bad', RVT),
                                   scan_file('Good', RVT)], host)

        self.assertIn('file is corrupt', report.libraries[0].skip_reason)
        self.assertEqual(report.libraries[1].item_count, 2)
        self.assertNotIn(('close', bad), host.calls)

    def test_dialogs_handled_during_open_are_kept_per_library(self):
        class Dismissing(FakeHost):
            def open_library(self, path, is_workshared):
                self.dismissed = ['Warning: upgraded ' + path]
                return FakeHost.open_library(self, path, is_workshared)

        report = self.run_refresh([scan_file('A', RVT), scan_file('B', RVT)],
                                  Dismissing())

        self.assertEqual([outcome.dismissed for outcome in report.libraries],
                         [['Warning: upgraded L:\\Lib\\A.rvt'],
                          ['Warning: upgraded L:\\Lib\\B.rvt']])

    def test_workshared_flag_is_passed_to_open(self):
        path = LIB + '\\Central.rvt'
        host = FakeHost(versions={path: (2026, True)})

        self.run_refresh([scan_file('Central', RVT)], host)

        self.assertIn(('open', path, True), host.calls)


class CancelAndProgressTests(RefreshTestCase):
    def test_cancel_between_files_keeps_what_was_read(self):
        files = [scan_file('A'), scan_file('B'), scan_file('Lib', RVT)]
        checks = []

        def should_cancel():
            checks.append(1)
            return len(checks) > 1

        report = self.run_refresh(files, FakeHost(),
                                  should_cancel=should_cancel)

        self.assertTrue(report.cancelled)
        self.assertEqual(report.family_count, 1)
        self.assertEqual(report.libraries, [])
        self.assertEqual(report.families_pruned, 0)

    def test_cancelled_scan_stops_before_listing(self):
        report = refresh.refresh(
            LIB, FakeHost(), self.catalog, self.cache,
            scan=fake_scan([scan_file('A')], cancelled=True))

        self.assertTrue(report.cancelled)
        self.assertEqual(len(self.catalog), 0)

    def test_progress_reports_each_stage(self):
        stages = []

        self.run_refresh([scan_file('A'), scan_file('Lib', RVT)], FakeHost(),
                         progress=lambda stage, done, total, name:
                         stages.append((stage, done, total, name)))

        self.assertEqual(stages, [('scan', 0, 0, 'Lib'),
                                  ('families', 0, 1, 'A'),
                                  ('libraries', 0, 1, 'Lib')])


class UpgradeCacheTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix='fs_upgrade_')
        self.cache = UpgradeCache(self.folder)

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def make_copy(self, library, size=10, modified=100.0):
        copy = self.cache.copy_path(library, 2026)
        with open(copy, 'w') as handle:
            handle.write('rvt')
        self.cache.record(library, size, modified, 2026, 2024)
        return copy

    def test_copy_path_ignores_case_and_separators(self):
        self.assertEqual(self.cache.copy_path('L:\\Lib\\A.rvt', 2026),
                         self.cache.copy_path('l:/lib/a.RVT', 2026))
        self.assertNotEqual(self.cache.copy_path('L:\\Lib\\A.rvt', 2026),
                            self.cache.copy_path('L:\\Lib\\A.rvt', 2027))

    def test_find_returns_a_current_copy(self):
        copy = self.make_copy('L:\\Lib\\A.rvt')

        self.assertEqual(self.cache.find('L:\\Lib\\A.rvt', 10, 101.0, 2026),
                         copy)

    def test_stale_or_missing_copies_are_not_found(self):
        copy = self.make_copy('L:\\Lib\\A.rvt')

        self.assertIsNone(self.cache.find('L:\\Lib\\A.rvt', 11, 100.0, 2026))
        self.assertIsNone(self.cache.find('L:\\Lib\\A.rvt', 10, 200.0, 2026))
        os.remove(copy)
        self.assertIsNone(self.cache.find('L:\\Lib\\A.rvt', 10, 100.0, 2026))

    def test_remove_deletes_the_copy_and_its_record(self):
        self.make_copy('L:\\Lib\\A.rvt')

        self.assertTrue(self.cache.remove('L:\\Lib\\A.rvt', 2026))
        self.assertEqual(os.listdir(self.folder), [])
        self.assertFalse(self.cache.remove('L:\\Lib\\A.rvt', 2026))

    def test_default_folder_is_local(self):
        from family_studio import upgrade_cache
        folder = upgrade_cache.default_cache_folder(
            {'LOCALAPPDATA': 'C:\\Local', 'APPDATA': 'C:\\Roaming'})
        self.assertTrue(folder.startswith('C:\\Local'))
        self.assertTrue(folder.endswith('upgraded'))


if __name__ == '__main__':
    unittest.main()
