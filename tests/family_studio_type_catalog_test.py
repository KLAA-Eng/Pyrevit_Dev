# -*- coding: utf-8 -*-
"""Tests for lib/family_studio/type_catalog.py (host-independent)."""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))

from family_studio.type_catalog import (  # noqa: E402
    CatalogColumn, catalog_path_for, decode_catalog_bytes, family_name_for_file,
    find_loaded_family, find_types_in_other_families, parse_catalog,
    partition_new_types, read_catalog,
    split_csv_line)

SAMPLE = (
    ',d##LENGTH##INCHES,bf##LENGTH##INCHES,A##AREA##SQUARE_INCHES,'
    'Ix##OTHER##,Code Name##OTHER##\r\n'
    'W10X12,9.87,3.96,3.54,53.8,"W10, light"\r\n'
    '\r\n'
    'W12X26,12.2,6.49,7.65,204,\r\n'
)


class SplitCsvLineTest(unittest.TestCase):

    def test_plain_and_quoted_cells(self):
        self.assertEqual(split_csv_line('a, b ,"c, d","e ""q"""'),
                         ['a', 'b', 'c, d', 'e "q"'])

    def test_empty_first_cell(self):
        self.assertEqual(split_csv_line(',x##LENGTH##FEET'), ['', 'x##LENGTH##FEET'])


class CatalogColumnTest(unittest.TestCase):

    def test_known_units_get_short_labels(self):
        self.assertEqual(CatalogColumn('d##LENGTH##INCHES').label, 'd (in)')
        self.assertEqual(CatalogColumn('A##AREA##SQUARE_INCHES').label, u'A (in\u00b2)')

    def test_autodesk_structural_headers(self):
        # Header shapes seen in the out-of-the-box steel catalogs, including
        # the mixed-case unit token and the lowercase "other" type.
        self.assertEqual(
            CatalogColumn('Section Area##SECTION_AREA##SQUARE_INCHES').label,
            u'Section Area (in\u00b2)')
        self.assertEqual(
            CatalogColumn('Perimeter##SURFACE_AREA##SQUARE_FEET_PER_FOOT').label,
            u'Perimeter (ft\u00b2/ft)')
        self.assertEqual(
            CatalogColumn('Warping Constant##WARPING_CONSTANT##INCHES_TO_THE_SIxTH_POWER').label,
            u'Warping Constant (in\u2076)')
        key = CatalogColumn('Section Name Key##other##')
        self.assertEqual((key.kind, key.label), ('OTHER', 'Section Name Key'))

    def test_unknown_and_missing_units(self):
        self.assertEqual(CatalogColumn('W##MASS##KIPS_PER_FOOT').label, 'W (kips per foot)')
        self.assertEqual(CatalogColumn('Ix##OTHER##').label, 'Ix')
        self.assertEqual(CatalogColumn('Plain').kind, 'OTHER')


class ParseCatalogTest(unittest.TestCase):

    def test_parses_columns_and_types(self):
        catalog = parse_catalog(SAMPLE)
        self.assertEqual([c.name for c in catalog.columns], ['d', 'bf', 'A', 'Ix', 'Code Name'])
        self.assertEqual(catalog.type_names, ['W10X12', 'W12X26'])
        self.assertEqual(catalog.types[0].values[-1], 'W10, light')

    def test_properties_skip_blank_values(self):
        catalog = parse_catalog(SAMPLE)
        props = catalog.types[1].properties(catalog.columns)
        self.assertEqual([c.name for c, _ in props], ['d', 'bf', 'A', 'Ix'])

    def test_short_rows_are_padded_and_nameless_rows_skipped(self):
        catalog = parse_catalog(',a##OTHER##,b##OTHER##\nT1,1\n,2,3\n')
        self.assertEqual(catalog.types[0].values, ['1', ''])
        self.assertEqual(catalog.skipped_lines, [3])

    def test_empty_catalog_raises(self):
        with self.assertRaises(ValueError):
            parse_catalog('\n \n')


class PartitionNewTypesTest(unittest.TestCase):

    def test_existing_types_match_case_insensitively(self):
        to_load, already = partition_new_types(
            ['W12x26', 'W14x22', 'W16x31'], ['W12X26', 'W18x40'])
        self.assertEqual(to_load, ['W14x22', 'W16x31'])
        self.assertEqual(already, {'W12x26': 'W12X26'})

    def test_repeats_and_spaces_are_collapsed(self):
        to_load, already = partition_new_types(['W8x10', 'w8X10 ', 'W6x9'], [])
        self.assertEqual((to_load, already), (['W8x10', 'W6x9'], {}))

    def test_nothing_new(self):
        self.assertEqual(partition_new_types(['A'], ['a']), ([], {'A': 'a'}))


class FindLoadedFamilyTest(unittest.TestCase):

    FAMILIES = [(11, 'W Shapes', 'framing'), (12, 'W Shapes', 'columns'),
                (13, 'HSS Shapes', 'framing')]

    def test_matches_name_and_category(self):
        self.assertEqual(find_loaded_family(
            r'\\server\lib\W Shapes.rfa', 'framing', self.FAMILIES), 11)
        self.assertEqual(find_loaded_family(
            '/lib/w shapes.RFA', 'columns', self.FAMILIES), 12)

    def test_other_category_or_name_never_matches(self):
        self.assertIsNone(find_loaded_family('W Shapes.rfa', 'walls', self.FAMILIES))
        self.assertIsNone(find_loaded_family('C Shapes.rfa', 'framing', self.FAMILIES))

    def test_ambiguous_match_returns_none(self):
        families = self.FAMILIES + [(14, 'w shapes', 'framing')]
        self.assertIsNone(find_loaded_family('W Shapes.rfa', 'framing', families))

    def test_family_name_for_file(self):
        self.assertEqual(family_name_for_file(r'C:\a\W Shapes.rfa'), 'W Shapes')


class FindTypesInOtherFamiliesTest(unittest.TestCase):

    TYPES = [(1, 'W6x16', 10, 'W Shapes - Copy', 'framing'),
             (2, 'W6X16', 11, 'W Shapes', 'framing'),
             (3, 'W6x16', 12, 'W Columns', 'columns'),
             (4, 'W8x10', 11, 'W Shapes', 'framing')]

    def test_finds_same_type_in_other_family_of_same_category(self):
        found = find_types_in_other_families(['W6x16', 'W4x13'], 'framing',
                                             self.TYPES, own_family_id=11)
        self.assertEqual(found, {'W6x16': [(1, 'W Shapes - Copy')]})

    def test_no_own_family_lists_every_match_sorted(self):
        found = find_types_in_other_families(['w6x16'], 'framing', self.TYPES)
        self.assertEqual(found, {'w6x16': [(2, 'W Shapes'), (1, 'W Shapes - Copy')]})

    def test_other_categories_are_ignored(self):
        self.assertEqual(find_types_in_other_families(
            ['W6x16'], 'walls', self.TYPES), {})


class DecodeTest(unittest.TestCase):

    def test_encodings(self):
        text = SAMPLE
        for data in (text.encode('utf-16'),            # BOM
                     text.encode('utf-16-le'),         # no BOM
                     b'\xef\xbb\xbf' + text.encode('utf-8'),
                     text.encode('utf-8'),
                     text.encode('cp1252')):
            self.assertEqual(decode_catalog_bytes(data), text)

    def test_cp1252_fallback(self):
        self.assertEqual(decode_catalog_bytes(u'x\u00b0'.encode('cp1252')), u'x\u00b0')


class CatalogFileTest(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.folder)

    def test_finds_catalog_beside_family_and_reads_it(self):
        family = os.path.join(self.folder, 'W Shapes.rfa')
        catalog = os.path.join(self.folder, 'W Shapes.txt')
        open(family, 'wb').close()
        with open(catalog, 'wb') as handle:
            handle.write(SAMPLE.encode('utf-16'))
        found = catalog_path_for(family)
        self.assertEqual(os.path.normcase(found), os.path.normcase(catalog))
        self.assertEqual(read_catalog(found).type_names, ['W10X12', 'W12X26'])

    def test_missing_catalog(self):
        self.assertIsNone(catalog_path_for(os.path.join(self.folder, 'Solo.rfa')))

    def test_case_insensitive_match(self):
        path = catalog_path_for(
            '/srv/lib/W Shapes.rfa',
            listdir=lambda folder: ['w shapes.TXT', 'other.txt'],
            exists=lambda candidate: False)
        self.assertEqual(path, os.path.join('/srv/lib', 'w shapes.TXT'))


if __name__ == '__main__':
    unittest.main()
