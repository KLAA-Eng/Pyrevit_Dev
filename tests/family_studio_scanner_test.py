"""Tests for the Family Studio folder scanner (FSP-004).

The V1 scanner cases are ported first; the rest cover what the Python scanner
adds. Real temporary folders exercise the CPython backend, and a fake backend
covers links and read failures that need special permissions on Windows.
"""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))

from family_studio import scanner  # noqa: E402
from family_studio.scanner import (  # noqa: E402
    RFA, RVT, ScanEntry, ScanFile, find_duplicates, is_backup_name, scan)


class TempLibrary(object):
    """A temporary folder tree for scanner tests."""

    def __init__(self):
        self.path = tempfile.mkdtemp(prefix='fs_scan_')

    def write(self, relative, content='x'):
        full = os.path.join(self.path, *relative.split('/'))
        folder = os.path.dirname(full)
        if not os.path.isdir(folder):
            os.makedirs(folder)
        with open(full, 'w') as stream:
            stream.write(content)
        return full

    def folder(self, relative):
        full = os.path.join(self.path, *relative.split('/'))
        if not os.path.isdir(full):
            os.makedirs(full)
        return full

    def cleanup(self):
        shutil.rmtree(self.path, ignore_errors=True)


class FakeFileSystem(object):
    """In-memory backend: folders map to lists of ``ScanEntry``."""

    def __init__(self, folders, reparse=(), failing=()):
        self.folders = folders
        self.reparse = set(reparse)
        self.failing = set(failing)

    def full_path(self, path):
        return path

    def is_dir(self, path):
        return path in self.folders

    def is_reparse(self, path):
        return path in self.reparse

    def list_entries(self, folder):
        if folder in self.failing:
            raise IOError('Access is denied')
        return self.folders[folder]


def file_entry(folder, name, size=1, reparse=False):
    return ScanEntry(name, folder + '\\' + name, False, reparse, size, 0.0)


def dir_entry(folder, name, reparse=False):
    return ScanEntry(name, folder + '\\' + name, True, reparse)


class V1ScannerCaseTests(unittest.TestCase):
    """Cases ported from V1 ScannerAndChangeDetectorTests."""

    def setUp(self):
        self.lib = TempLibrary()

    def tearDown(self):
        self.lib.cleanup()

    def test_returns_only_library_files_in_deterministic_order(self):
        root = self.lib.folder('library')
        self.lib.write('library/zeta.RFA', 'z')
        self.lib.write('library/readme.txt', 'ignore')
        self.lib.write('library/nested/alpha.rfa', 'a')

        result = scan(root)

        names = [os.path.basename(item.path) for item in result.files]
        self.assertEqual(names, ['alpha.rfa', 'zeta.RFA'])
        self.assertEqual(result.issues, [])

    def test_reports_missing_root_without_inventing_files(self):
        result = scan(os.path.join(self.lib.path, 'missing'))

        self.assertEqual(result.files, [])
        self.assertEqual(len(result.issues), 1)
        self.assertIn('does not exist', result.issues[0].message)

    def test_deduplicates_files_from_overlapping_roots(self):
        root = self.lib.folder('library')
        self.lib.write('library/Desk.rfa', 'fixture')

        result = scan([root, root, os.path.join(root, '.')])

        self.assertEqual(len(result.files), 1)
        self.assertEqual(result.issues, [])


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.lib = TempLibrary()

    def tearDown(self):
        self.lib.cleanup()

    def test_finds_rvt_library_files_as_well_as_families(self):
        self.lib.write('Details_2024.rvt')
        self.lib.write('Families/Desk.rfa')
        self.lib.write('Families/Desk.rft')
        self.lib.write('Template.rte')

        result = scan(self.lib.path)

        self.assertEqual([(item.kind, item.name) for item in result.files],
                         [(RVT, 'Details_2024'), (RFA, 'Desk')])
        self.assertEqual(result.count(RFA), 1)
        self.assertEqual(result.count(RVT), 1)

    def test_skips_and_counts_revit_backup_copies(self):
        self.lib.write('Desk.rfa')
        self.lib.write('Desk.0001.rfa')
        self.lib.write('Details.0012.RVT')

        result = scan(self.lib.path)

        self.assertEqual([item.name for item in result.files], ['Desk'])
        self.assertEqual(result.skipped_backups, 2)

    def test_backup_rule_needs_exactly_four_digits(self):
        self.assertTrue(is_backup_name('W Shapes.0001.rfa'))
        self.assertFalse(is_backup_name('Beam.001.rfa'))
        self.assertFalse(is_backup_name('Bracket 2024.rfa'))
        self.assertFalse(is_backup_name('Level.2024.Notes.rfa'))

    def test_records_size_time_and_family_name(self):
        self.lib.write('W Shapes.rfa', '12345')

        item = scan(self.lib.path).files[0]

        self.assertEqual(item.name, 'W Shapes')
        self.assertEqual(item.size, 5)
        self.assertGreater(item.modified, 0)
        self.assertIsNone(item.file_hash)

    def test_notes_a_type_catalog_beside_the_family(self):
        self.lib.write('Steel/W Shapes.rfa')
        catalog = self.lib.write('Steel/w shapes.TXT')
        self.lib.write('Steel/C Shapes.rfa')

        files = dict((item.name, item) for item in scan(self.lib.path).files)

        self.assertEqual(os.path.normcase(files['W Shapes'].catalog_path),
                         os.path.normcase(catalog))
        self.assertIsNone(files['C Shapes'].catalog_path)

    def test_rvt_files_never_get_a_catalog(self):
        self.lib.write('Details.rvt')
        self.lib.write('Details.txt')

        self.assertIsNone(scan(self.lib.path).files[0].catalog_path)

    def test_blank_root_is_reported(self):
        result = scan('  ')

        self.assertEqual(result.files, [])
        self.assertIn('empty', result.issues[0].message)

    def test_root_that_is_a_file_is_reported(self):
        path = self.lib.write('Desk.rfa')

        result = scan(path)

        self.assertEqual(result.files, [])
        self.assertEqual(len(result.issues), 1)


class ContainmentTests(unittest.TestCase):
    def test_linked_root_is_not_scanned(self):
        fs = FakeFileSystem({'L:\\lib': [file_entry('L:\\lib', 'A.rfa')]},
                            reparse=['L:\\lib'])

        result = scan('L:\\lib', file_system=fs)

        self.assertEqual(result.files, [])
        self.assertIn('Linked folders', result.issues[0].message)

    def test_linked_folders_and_files_are_reported_and_skipped(self):
        fs = FakeFileSystem({
            'L:\\lib': [
                dir_entry('L:\\lib', 'Junction', reparse=True),
                file_entry('L:\\lib', 'Linked.rfa', reparse=True),
                file_entry('L:\\lib', 'Real.rfa'),
            ],
        })

        result = scan('L:\\lib', file_system=fs)

        self.assertEqual([item.name for item in result.files], ['Real'])
        self.assertEqual(sorted(issue.path for issue in result.issues),
                         ['L:\\lib\\Junction', 'L:\\lib\\Linked.rfa'])

    def test_unreadable_folder_does_not_stop_the_scan(self):
        fs = FakeFileSystem({
            'L:\\lib': [dir_entry('L:\\lib', 'Locked'),
                        dir_entry('L:\\lib', 'Open')],
            'L:\\lib\\Locked': [],
            'L:\\lib\\Open': [file_entry('L:\\lib\\Open', 'Desk.rfa')],
        }, failing=['L:\\lib\\Locked'])

        result = scan('L:\\lib', file_system=fs)

        self.assertEqual([item.name for item in result.files], ['Desk'])
        self.assertEqual(len(result.issues), 1)
        self.assertEqual(result.issues[0].path, 'L:\\lib\\Locked')
        self.assertIn('Access is denied', result.issues[0].message)

    def test_unreadable_root_is_one_issue(self):
        fs = FakeFileSystem({'L:\\lib': []}, failing=['L:\\lib'])

        result = scan('L:\\lib', file_system=fs)

        self.assertEqual(result.files, [])
        self.assertEqual(len(result.issues), 1)

    def test_subfolders_are_visited_in_name_order(self):
        visited = []

        class Recording(FakeFileSystem):
            def list_entries(self, folder):
                visited.append(folder)
                return FakeFileSystem.list_entries(self, folder)

        fs = Recording({
            'L:\\lib': [dir_entry('L:\\lib', 'b'), dir_entry('L:\\lib', 'A'),
                        dir_entry('L:\\lib', 'c')],
            'L:\\lib\\A': [], 'L:\\lib\\b': [], 'L:\\lib\\c': [],
        })

        scan('L:\\lib', file_system=fs)

        self.assertEqual(visited, ['L:\\lib', 'L:\\lib\\A', 'L:\\lib\\b',
                                   'L:\\lib\\c'])

    def test_cancel_stops_the_scan_and_keeps_what_was_found(self):
        fs = FakeFileSystem({
            'L:\\lib': [file_entry('L:\\lib', 'First.rfa'),
                        dir_entry('L:\\lib', 'Next')],
            'L:\\lib\\Next': [file_entry('L:\\lib\\Next', 'Second.rfa')],
        })
        calls = []

        def should_cancel():
            calls.append(1)
            return len(calls) > 1

        result = scan('L:\\lib', file_system=fs, should_cancel=should_cancel)

        self.assertTrue(result.cancelled)
        self.assertEqual([item.name for item in result.files], ['First'])

    def test_progress_reports_folders_and_files(self):
        fs = FakeFileSystem({
            'L:\\lib': [file_entry('L:\\lib', 'A.rfa'),
                        dir_entry('L:\\lib', 'Sub')],
            'L:\\lib\\Sub': [file_entry('L:\\lib\\Sub', 'B.rvt')],
        })
        reports = []

        scan('L:\\lib', file_system=fs,
             progress=lambda folders, files: reports.append((folders, files)))

        self.assertEqual(reports, [(1, 1), (2, 2)])


def make_file(path, size, kind=RFA):
    name = os.path.splitext(path.split('\\')[-1])[0]
    return ScanFile(path, kind, name, size, 0.0)


class DuplicateTests(unittest.TestCase):
    def test_v1_case_exact_copy_and_same_name_variant(self):
        # Ported from V1 CatalogFiltersAndDuplicateSignals: two identical
        # Desk files and a differing Desk-named family.
        files = [make_file('L:\\a\\Desk.rfa', 10),
                 make_file('L:\\b\\Desk.rfa', 10),
                 make_file('L:\\c\\Desk.rfa', 10)]
        contents = {'L:\\a\\Desk.rfa': 'same', 'L:\\b\\Desk.rfa': 'same',
                    'L:\\c\\Desk.rfa': 'different'}

        info, issues = find_duplicates(files, hasher=contents.get)

        first = info['L:\\a\\Desk.rfa']
        self.assertEqual(first.exact_copy_count, 2)
        self.assertEqual(first.name_variant_count, 2)
        self.assertIn('Exact copy (2 paths)', first.label)
        self.assertEqual(info['L:\\c\\Desk.rfa'].label,
                         'Same-name variant (2 versions)')
        self.assertEqual(issues, [])

    def test_only_files_with_matching_sizes_are_hashed(self):
        files = [make_file('L:\\A.rfa', 10), make_file('L:\\B.rfa', 10),
                 make_file('L:\\C.rfa', 99)]
        hashed = []

        def hasher(path):
            hashed.append(path)
            return 'same'

        info, _ = find_duplicates(files, hasher=hasher)

        self.assertEqual(sorted(hashed), ['L:\\A.rfa', 'L:\\B.rfa'])
        self.assertIsNone(files[2].file_hash)
        self.assertEqual(info['L:\\C.rfa'].label, 'Unique')

    def test_same_name_with_different_sizes_is_a_variant_without_hashing(self):
        files = [make_file('L:\\a\\Desk.rfa', 10),
                 make_file('L:\\b\\DESK.rfa', 20)]

        info, _ = find_duplicates(files, hasher=lambda path: self.fail(path))

        self.assertEqual(info['L:\\a\\Desk.rfa'].name_variant_count, 2)
        self.assertFalse(info['L:\\a\\Desk.rfa'].has_exact_copies)

    def test_same_name_across_kinds_is_not_a_variant(self):
        files = [make_file('L:\\Desk.rfa', 10),
                 make_file('L:\\Desk.rvt', 20, kind=RVT)]

        info, _ = find_duplicates(files)

        self.assertEqual(info['L:\\Desk.rfa'].label, 'Unique')

    def test_unreadable_file_is_reported_and_treated_as_unique(self):
        files = [make_file('L:\\A.rfa', 10), make_file('L:\\B.rfa', 10)]

        def hasher(path):
            if path == 'L:\\B.rfa':
                raise IOError('The network path was not found')
            return 'abc'

        info, issues = find_duplicates(files, hasher=hasher)

        self.assertEqual(info['L:\\A.rfa'].exact_copy_count, 1)
        self.assertEqual(info['L:\\B.rfa'].label, 'Unique')
        self.assertEqual([issue.path for issue in issues], ['L:\\B.rfa'])

    def test_real_files_are_hashed_with_sha256(self):
        lib = TempLibrary()
        try:
            lib.write('a/Desk.rfa', 'same bytes')
            lib.write('b/Desk.rfa', 'same bytes')
            lib.write('c/Desk.rfa', 'diff bytes')
            files = scan(lib.path).files

            info, issues = find_duplicates(files)

            self.assertEqual(issues, [])
            self.assertEqual(len(files[0].file_hash), 64)
            self.assertEqual(info[files[0].path].exact_copy_count, 2)
            self.assertEqual(info[files[2].path].name_variant_count, 2)
        finally:
            lib.cleanup()

    def test_sha256_matches_known_digest(self):
        lib = TempLibrary()
        try:
            path = lib.write('abc.rfa', 'abc')
            self.assertEqual(
                scanner.sha256_file(path),
                'BA7816BF8F01CFEA414140DE5DAE2223'
                'B00361A396177A9CB410FF61F20015AD')
        finally:
            lib.cleanup()


@unittest.skipUnless(os.name == 'nt', 'Windows junctions only')
class WindowsJunctionTests(unittest.TestCase):
    def test_real_junction_is_reported_and_not_followed(self):
        import subprocess
        lib = TempLibrary()
        try:
            target = lib.folder('outside')
            lib.write('outside/Hidden.rfa')
            root = lib.folder('library')
            lib.write('library/Real.rfa')
            junction = os.path.join(root, 'Link')
            made = subprocess.call(
                ['cmd', '/c', 'mklink', '/J', junction, target],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if made != 0:
                self.skipTest('Could not create a junction')

            result = scan(root)

            self.assertEqual([item.name for item in result.files], ['Real'])
            self.assertEqual([os.path.basename(issue.path)
                              for issue in result.issues], ['Link'])
        finally:
            lib.cleanup()


if __name__ == '__main__':
    unittest.main()
