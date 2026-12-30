# -*- coding: utf-8 -*-
"""Tests for Part Atom parsing and the family details cache (FSP-006).

The XML below is a made-up family written in the structure Revit 2024 and
2026 produced in the FSP-006 check. No library content is used. The two
namespace labels are the fixed names Revit writes into every Part Atom file;
nothing is fetched from them.
"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))

from family_studio import details_cache  # noqa: E402
from family_studio.details_cache import FamilyDetailsCache  # noqa: E402
from family_studio.part_atom import FamilyDetails, parse  # noqa: E402

SAMPLE = u'''<?xml version="1.0" encoding="UTF-8"?>
<entry xmlns="http://www.w3.org/2005/Atom"
       xmlns:A="urn:schemas-autodesk-com:partatom">
  <title>Sample Dowel</title><id></id>
  <updated>2026-12-30T13:40:45Z</updated>
  <A:taxonomy><term>adsk:revit</term><label>Autodesk Revit</label></A:taxonomy>
  <A:taxonomy><term>adsk:revit:grouping</term>
    <label>Autodesk Revit Grouping</label></A:taxonomy>
  <category><term>32.11.13</term><scheme>std:oc1</scheme></category>
  <category><term>Detail Items</term><scheme>adsk:revit:grouping</scheme></category>
  <link rel="design-2d" type="application/rfa" href=".">
    <A:design-file><A:title>Sample Dowel.rfa</A:title>
      <A:product>Revit</A:product>
      <A:product-version>2024</A:product-version>
    </A:design-file></link>
  <A:features><A:feature><A:title>Family Parameters</A:title>
    <A:group><A:title>Structural</A:title>
      <Section_Shape displayName="Section Shape" type="system"
                     typeOfParameter="Text">Not Defined</Section_Shape>
    </A:group>
    <A:group><A:title>Identity Data</A:title></A:group>
    <A:group><A:title>Other</A:title>
      <Shared type="system" typeOfParameter="Yes/No">No</Shared>
    </A:group>
  </A:feature></A:features>
  <A:family type="user"><A:variationCount>2</A:variationCount>
    <A:part type="user"><title>#3</title>
      <bend_length displayName="bend length" type="custom"
                   typeOfParameter="Length" units="&quot;">2 1/2"</bend_length>
      <Size type="custom" typeOfParameter="Integer">3</Size>
      <Material type="custom" typeOfParameter="Text">Steel</Material>
    </A:part>
    <A:part type="user"><title>#4</title>
      <bend_length displayName="bend length" type="custom"
                   typeOfParameter="Length" units="&quot;">3"</bend_length>
      <Size type="custom" typeOfParameter="Integer">4</Size>
      <Material type="custom" typeOfParameter="Text">Steel</Material>
      <Note type="custom" typeOfParameter="Text"/>
    </A:part>
  </A:family>
</entry>'''


class ParseTests(unittest.TestCase):
    def setUp(self):
        self.details = parse(SAMPLE.encode('utf-8'))

    def test_reads_name_category_and_product_version(self):
        self.assertEqual(self.details.name, 'Sample Dowel')
        self.assertEqual(self.details.category, 'Detail Items')
        # The Revit that produced the XML, not the family's saved version.
        self.assertEqual(self.details.product_version, 2024)

    def test_category_comes_from_the_revit_grouping_scheme(self):
        # The classification category listed first is not the Revit one.
        self.assertNotEqual(self.details.category, '32.11.13')

    def test_reads_family_parameters_with_groups(self):
        parameters = [(item.name, item.value, item.group, item.data_type,
                       item.source)
                      for item in self.details.family_parameters]
        self.assertEqual(parameters, [
            ('Section Shape', 'Not Defined', 'Structural', 'Text', 'system'),
            ('Shared', 'No', 'Other', 'Yes/No', 'system'),
        ])

    def test_reads_types_in_file_order_with_formatted_values(self):
        self.assertEqual(self.details.type_names, ['#3', '#4'])
        first = self.details.types[0]
        self.assertEqual([(item.name, item.value) for item in first.parameters],
                         [('bend length', '2 1/2"'), ('Size', '3'),
                          ('Material', 'Steel')])

    def test_names_without_display_name_turn_underscores_into_spaces(self):
        xml = SAMPLE.replace('displayName="bend length" ', '')
        details = parse(xml)
        self.assertEqual(details.types[0].parameters[0].name, 'bend length')

    def test_empty_parameter_has_empty_value(self):
        note = self.details.types[1].parameters[-1]
        self.assertEqual((note.name, note.value), ('Note', ''))

    def test_search_parameters_keep_shared_values_only(self):
        found = self.details.search_parameters()
        self.assertEqual(found['Section Shape'], 'Not Defined')
        self.assertEqual(found['Material'], 'Steel')
        self.assertEqual(found['bend length'], '')
        self.assertEqual(found['Size'], '')
        self.assertIn('Note', found)

    def test_accepts_text_as_well_as_bytes(self):
        self.assertEqual(parse(SAMPLE).type_names, ['#3', '#4'])

    def test_non_ascii_values_survive(self):
        xml = SAMPLE.replace('>Steel<', u'>Acier galvanisé<', 1)
        details = parse(xml.encode('utf-8'))
        self.assertEqual(details.types[0].parameters[2].value,
                         u'Acier galvanisé')

    def test_family_without_types_or_version(self):
        xml = (u'<entry xmlns="http://www.w3.org/2005/Atom">'
               u'<title>Bare</title></entry>')
        details = parse(xml)
        self.assertEqual((details.name, details.category,
                          details.product_version, details.types),
                         ('Bare', '', None, []))

    def test_rejects_other_xml(self):
        with self.assertRaises(ValueError):
            parse(u'<feed xmlns="http://www.w3.org/2005/Atom"/>')
        with self.assertRaises(ValueError):
            parse(u'not xml')

    def test_round_trips_through_a_dict(self):
        copy = FamilyDetails.from_dict(
            json.loads(json.dumps(self.details.to_dict())))
        self.assertEqual(copy.to_dict(), self.details.to_dict())


class CacheTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix='fs_cache_')
        self.path = os.path.join(self.folder, 'sub', 'cache.json')
        self.details = parse(SAMPLE)

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def write_raw(self, data):
        os.makedirs(os.path.dirname(self.path))
        with io.open(self.path, 'w', encoding='utf-8') as handle:
            handle.write(data if isinstance(data, type(u''))
                         else json.dumps(data))

    def test_default_path_prefers_local_app_data(self):
        path = details_cache.default_cache_path(
            {'LOCALAPPDATA': 'C:\\Local', 'APPDATA': 'C:\\Roaming'})
        self.assertTrue(path.startswith('C:\\Local'))
        self.assertTrue(path.endswith('family_details_cache.json'))
        self.assertTrue(details_cache.default_cache_path(
            {'APPDATA': 'C:\\Roaming'}).startswith('C:\\Roaming'))

    def test_saved_details_come_back_in_a_new_session(self):
        cache = FamilyDetailsCache(self.path).load()
        cache.put('L:\\Lib\\Dowel.rfa', 100, 1000.0, self.details)
        self.assertTrue(cache.save())

        reloaded = FamilyDetailsCache(self.path).load()
        found = reloaded.get('l:/lib/DOWEL.rfa', 100, 1000.0)

        self.assertEqual(found.to_dict(), self.details.to_dict())

    def test_non_ascii_values_are_saved_and_read_back(self):
        # Revit 2026 found a degree sign in a real family; IronPython's json
        # failed on it in ASCII-only mode.
        xml = SAMPLE.replace('>Steel<', u'>45\u00b0 bend<', 1)
        details = parse(xml)
        cache = FamilyDetailsCache(self.path).load()
        cache.put(u'L:\\Lib\\Dowel \u00e9.rfa', 1, 1.0, details)

        self.assertTrue(cache.save())
        with io.open(self.path, 'r', encoding='utf-8') as handle:
            self.assertIn(u'45\u00b0 bend', handle.read())
        found = FamilyDetailsCache(self.path).load().get(
            u'L:\\Lib\\Dowel \u00e9.rfa', 1, 1.0)
        self.assertEqual(found.types[0].parameters[2].value, u'45\u00b0 bend')

    def test_a_changed_file_is_not_served_from_the_cache(self):
        cache = FamilyDetailsCache(self.path).load()
        cache.put('L:\\Lib\\Dowel.rfa', 100, 1000.0, self.details)

        self.assertIsNone(cache.get('L:\\Lib\\Dowel.rfa', 101, 1000.0))
        self.assertIsNone(cache.get('L:\\Lib\\Dowel.rfa', 100, 1010.0))
        self.assertIsNotNone(cache.get('L:\\Lib\\Dowel.rfa', 100, 1001.5))

    def test_unknown_file_is_not_cached(self):
        cache = FamilyDetailsCache(self.path).load()
        self.assertIsNone(cache.get('L:\\Lib\\Other.rfa', 1, 1.0))

    def test_save_skips_writing_when_nothing_changed(self):
        cache = FamilyDetailsCache(self.path).load()
        self.assertFalse(cache.save())
        self.assertFalse(os.path.exists(self.path))

    def test_prune_drops_missing_files_in_the_scanned_folder_only(self):
        cache = FamilyDetailsCache(self.path).load()
        cache.put('L:\\Lib\\A.rfa', 1, 1.0, self.details)
        cache.put('L:\\Lib\\Sub\\Gone.rfa', 1, 1.0, self.details)
        cache.put('L:\\Library2\\Keep.rfa', 1, 1.0, self.details)

        dropped = cache.prune('L:\\Lib', ['L:\\Lib\\A.rfa'])

        self.assertEqual(dropped, 1)
        self.assertEqual(len(cache), 2)
        self.assertIsNotNone(cache.get('L:\\Library2\\Keep.rfa', 1, 1.0))
        self.assertTrue(cache.dirty)

    def test_unreadable_file_starts_empty_and_is_replaced_on_save(self):
        self.write_raw(u'{not json')

        cache = FamilyDetailsCache(self.path).load()
        self.assertEqual(len(cache), 0)
        self.assertEqual(len(cache.warnings), 1)
        cache.put('L:\\Lib\\A.rfa', 1, 1.0, self.details)

        self.assertTrue(cache.save())
        self.assertEqual(len(FamilyDetailsCache(self.path).load()), 1)

    def test_newer_schema_is_used_but_never_overwritten(self):
        entry = {'path': 'L:\\Lib\\A.rfa', 'size': 1, 'modified': 1.0,
                 'details': self.details.to_dict()}
        self.write_raw({'schema_version': 99,
                        'entries': {'l:\\lib\\a.rfa': entry}})

        cache = FamilyDetailsCache(self.path).load()

        self.assertTrue(cache.read_only)
        self.assertIsNotNone(cache.get('L:\\Lib\\A.rfa', 1, 1.0))
        cache.put('L:\\Lib\\B.rfa', 1, 1.0, self.details)
        self.assertFalse(cache.save())

    def test_malformed_entries_are_ignored(self):
        self.write_raw({'schema_version': 1,
                        'entries': {'bad': {'size': 'x'}, 'worse': 3}})

        self.assertEqual(len(FamilyDetailsCache(self.path).load()), 0)


if __name__ == '__main__':
    unittest.main()
