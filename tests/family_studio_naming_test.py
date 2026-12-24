"""Tests for the Family Studio name-clash rule (" copy1", " copy2", ...)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))

from family_studio.naming import NameAllocator, unique_copy_name  # noqa: E402


class UniqueCopyNameTests(unittest.TestCase):
    def test_free_name_is_kept(self):
        self.assertEqual(unique_copy_name('STEEL TAGS', ['WOOD TAGS']), 'STEEL TAGS')

    def test_first_clash_gets_copy1(self):
        self.assertEqual(unique_copy_name('STEEL TAGS', ['STEEL TAGS']), 'STEEL TAGS copy1')

    def test_suffix_keeps_increasing_across_imports(self):
        existing = ['MAS-TD2', 'MAS-TD2 copy1', 'MAS-TD2 copy2']
        self.assertEqual(unique_copy_name('MAS-TD2', existing), 'MAS-TD2 copy3')

    def test_fills_the_first_gap(self):
        existing = ['A', 'A copy2']
        self.assertEqual(unique_copy_name('A', existing), 'A copy1')

    def test_clash_check_ignores_case_by_default(self):
        self.assertEqual(unique_copy_name('Steel Tags', ['STEEL TAGS']), 'Steel Tags copy1')
        self.assertEqual(unique_copy_name('Steel Tags', ['STEEL TAGS'], case_sensitive=True),
                         'Steel Tags')

    def test_blank_name_is_rejected(self):
        with self.assertRaises(ValueError):
            unique_copy_name('', [])


class NameAllocatorTests(unittest.TestCase):
    def test_batch_never_reuses_a_name(self):
        allocator = NameAllocator(['Grid A'])
        self.assertEqual(allocator.allocate('Grid A'), 'Grid A copy1')
        self.assertEqual(allocator.allocate('Grid A'), 'Grid A copy2')
        self.assertEqual(allocator.allocate('Grid B'), 'Grid B')
        self.assertEqual(allocator.allocate('Grid B'), 'Grid B copy1')

    def test_records_renames_for_the_report(self):
        allocator = NameAllocator(['STEEL TAGS'])
        allocator.allocate('STEEL TAGS')
        allocator.allocate('WOOD TAGS')
        self.assertEqual(allocator.renamed, [('STEEL TAGS', 'STEEL TAGS copy1')])


if __name__ == '__main__':
    unittest.main()
