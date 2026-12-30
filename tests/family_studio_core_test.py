"""Tests for the host-independent Family Studio core (FSP-003)."""
import datetime
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'lib'))

from family_studio import versions  # noqa: E402
from family_studio.catalog import SessionCatalog  # noqa: E402
from family_studio.models import (  # noqa: E402
    DRAFTING_VIEW, FAMILY, LEGEND, PROJECT_SOURCE_PATH, SCHEDULE, SOURCE_PROJECT,
    SOURCE_RFA, SOURCE_RVT, LibraryItem, make_key, normalize_path)
from family_studio.user_store import (  # noqa: E402
    MAX_RECENT, SCHEMA_VERSION, UserDataStore, default_user_data_path,
    normalize_tag)


LIBRARY = r'\\server\Library\Revit 2025\Typical Details.rvt'


def fixed_clock():
    return datetime.datetime(2026, 12, 24, 9, 30, 0)


def drafting(name, identity=None, path=LIBRARY):
    return LibraryItem(DRAFTING_VIEW, name, path, SOURCE_RVT, identity=identity)


class VersionRuleTests(unittest.TestCase):
    def test_parses_format_and_legacy_saved_in_version_text(self):
        self.assertEqual(versions.parse_version_year('2024'), 2024)
        self.assertEqual(versions.parse_version_year(
            'Autodesk Revit 2025 (Build: 25.0.2.419(x64))'), 2025)
        self.assertIsNone(versions.parse_version_year(''))
        self.assertIsNone(versions.parse_version_year('Build 12345'))

    def test_matching_version_opens_silently(self):
        decision = versions.gate('Details.rvt', 2025, 2025)
        self.assertEqual(decision['action'], versions.ALLOW)
        self.assertEqual(decision['message'], '')

    def test_older_version_asks_to_continue_and_names_both_versions(self):
        decision = versions.gate('Details.rvt', 2024, 2026)
        self.assertEqual(decision['status'], versions.OLDER)
        self.assertEqual(decision['action'], versions.CONFIRM)
        self.assertIn('2024', decision['message'])
        self.assertIn('2026', decision['message'])
        self.assertIn('several minutes', decision['message'])
        self.assertIn('Revit 2026 library is recommended', decision['message'])

    def test_newer_version_is_blocked(self):
        decision = versions.gate('Details.rvt', 2027, 2025)
        self.assertEqual(decision['status'], versions.NEWER)
        self.assertEqual(decision['action'], versions.BLOCK)
        self.assertIn('Revit 2025 library', decision['message'])

    def test_unknown_version_is_allowed_with_a_message(self):
        decision = versions.gate('Details.rvt', None, 2025)
        self.assertEqual(decision['status'], versions.UNKNOWN)
        self.assertEqual(decision['action'], versions.ALLOW)
        self.assertTrue(decision['message'])

    def test_mixed_folder_summary_flags_each_mismatch(self):
        summary = versions.summarize_mismatches(
            {'A.rfa': 2025, 'B.rfa': 2024, 'C.rfa': 2026, 'D.rfa': None}, 2025)
        self.assertEqual(summary['counts'],
                         {'match': 1, 'older': 1, 'newer': 1, 'unknown': 1})
        self.assertEqual(summary['files']['newer'], ['C.rfa'])
        self.assertIn('1 newer than Revit 2025', summary['message'])

    def test_all_matching_folder_has_no_status_message(self):
        summary = versions.summarize_mismatches({'A.rfa': 2025}, 2025)
        self.assertEqual(summary['message'], '')


class ItemModelTests(unittest.TestCase):
    def test_key_ignores_case_and_separator_differences(self):
        first = make_key(r'\\Server\Library\Details.RVT', DRAFTING_VIEW, 'abc')
        second = make_key('//server/library//details.rvt/', DRAFTING_VIEW, 'abc')
        self.assertEqual(first, second)
        self.assertTrue(first.startswith('\\\\server\\library'))

    def test_key_is_stable_across_rescans_using_identity_not_element_id(self):
        first = LibraryItem(DRAFTING_VIEW, 'Typ. Footing', LIBRARY, SOURCE_RVT,
                            identity='uid-1', element_id=101)
        second = LibraryItem(DRAFTING_VIEW, 'Typ. Footing (renamed)', LIBRARY,
                             SOURCE_RVT, identity='uid-1', element_id=999)
        self.assertEqual(first.key, second.key)

    def test_identity_defaults_to_name(self):
        item = LibraryItem(FAMILY, 'Beam Clip', r'C:\Lib\Beam Clip.rfa', SOURCE_RFA)
        self.assertTrue(item.key.endswith('|family|Beam Clip'))
        self.assertEqual(item.source_name, 'Beam Clip.rfa')

    def test_project_items_use_a_fixed_source(self):
        item = LibraryItem(FAMILY, 'Beam Clip', PROJECT_SOURCE_PATH, SOURCE_PROJECT)
        self.assertEqual(item.source_name, 'Active project')
        self.assertEqual(normalize_path(PROJECT_SOURCE_PATH), PROJECT_SOURCE_PATH)

    def test_round_trips_through_dict(self):
        item = LibraryItem(FAMILY, 'Beam Clip', r'C:\Lib\Beam Clip.rfa', SOURCE_RFA,
                           category='Structural Connections', type_names=['A', 'B'],
                           parameters={'Width': '6"'}, saved_version=2025,
                           file_hash='abc')
        clone = LibraryItem.from_dict(item.to_dict())
        self.assertEqual(clone.to_dict(), item.to_dict())
        self.assertEqual(clone.key, item.key)

    def test_rejects_unknown_kind_source_or_blank_name(self):
        with self.assertRaises(ValueError):
            LibraryItem('plan', 'x', LIBRARY, SOURCE_RVT)
        with self.assertRaises(ValueError):
            LibraryItem(FAMILY, 'x', LIBRARY, 'zip')
        with self.assertRaises(ValueError):
            LibraryItem(FAMILY, '', LIBRARY, SOURCE_RVT)


class SessionCatalogTests(unittest.TestCase):
    def test_adds_items_in_order_and_replaces_by_key(self):
        catalog = SessionCatalog(running_version=2025)
        self.assertTrue(catalog.add(drafting('B', 'uid-b')))
        self.assertTrue(catalog.add(drafting('A', 'uid-a')))
        self.assertFalse(catalog.add(drafting('B renamed', 'uid-b')))
        self.assertEqual([item.name for item in catalog.items()], ['B renamed', 'A'])
        self.assertEqual(len(catalog), 2)

    def test_filters_and_counts_by_kind(self):
        catalog = SessionCatalog(2025)
        catalog.add_many([
            drafting('Typ. Footing', 'u1'),
            LibraryItem(LEGEND, 'Wall Types', LIBRARY, SOURCE_RVT, identity='u2'),
            LibraryItem(SCHEDULE, 'Footing Schedule', LIBRARY, SOURCE_RVT, identity='u3'),
        ])
        self.assertEqual([i.name for i in catalog.items(LEGEND)], ['Wall Types'])
        self.assertEqual(catalog.counts()[DRAFTING_VIEW], 1)
        self.assertEqual(catalog.counts()[FAMILY], 0)
        with self.assertRaises(ValueError):
            catalog.items('plan')

    def test_sources_record_version_status_and_skips(self):
        catalog = SessionCatalog(2025)
        catalog.add_source(r'C:\Lib\New.rfa', SOURCE_RFA, 2026)
        catalog.add_source(r'C:\Lib\Old.rfa', SOURCE_RFA, 2024)
        catalog.mark_source_skipped(r'C:\Lib\New.rfa', 'Saved in a newer version.')
        catalog.mark_source_loaded(r'C:\Lib\Old.rfa')
        sources = dict((s.path, s) for s in catalog.sources())
        self.assertEqual(sources[r'C:\Lib\New.rfa'].version_status, versions.NEWER)
        self.assertFalse(sources[r'C:\Lib\New.rfa'].loaded)
        self.assertTrue(sources[r'C:\Lib\Old.rfa'].loaded)
        self.assertIn('1 older', catalog.version_summary()['message'])

    def test_remove_source_items_supports_a_single_file_rescan(self):
        catalog = SessionCatalog(2025)
        other = r'C:\Lib\Other.rvt'
        catalog.add_many([drafting('A', 'u1'), drafting('B', 'u2', path=other)])
        self.assertEqual(catalog.remove_source_items(LIBRARY), 1)
        self.assertEqual([i.name for i in catalog.items()], ['B'])

    def test_clear_empties_everything(self):
        catalog = SessionCatalog(2025)
        catalog.add_source(LIBRARY, SOURCE_RVT, 2025)
        catalog.add(drafting('A', 'u1'))
        catalog.clear()
        self.assertEqual(len(catalog), 0)
        self.assertEqual(catalog.sources(), [])


class UserDataStoreTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.path = os.path.join(self.folder, 'nested', 'user_data.json')
        self.key = drafting('Typ. Footing', 'uid-1').key

    def tearDown(self):
        shutil.rmtree(self.folder)

    def new_store(self):
        return UserDataStore(self.path, clock=fixed_clock).load()

    def test_default_path_uses_appdata_then_home(self):
        self.assertEqual(
            default_user_data_path({'APPDATA': r'C:\Users\me\AppData\Roaming'}),
            os.path.join(r'C:\Users\me\AppData\Roaming', 'KLCode', 'FamilyStudio',
                         'user_data.json'))
        self.assertTrue(default_user_data_path({}).endswith('user_data.json'))

    def test_missing_file_is_an_empty_store(self):
        store = self.new_store()
        self.assertEqual(store.favorites(), [])
        self.assertEqual(store.warnings, [])
        self.assertFalse(store.read_only)

    def test_everything_persists_across_save_and_load(self):
        store = self.new_store()
        store.add_tag(self.key, '  Foundation   details ')
        store.set_favorite(self.key)
        store.record_recent(self.key, 'copy')
        store.set_custom_thumbnail(self.key, r'C:\thumbs\footing.png')
        self.assertTrue(store.save())

        reloaded = self.new_store()
        self.assertEqual(reloaded.tags_for(self.key), ['Foundation details'])
        self.assertTrue(reloaded.is_favorite(self.key))
        self.assertEqual(reloaded.recent()[0]['action'], 'copy')
        self.assertEqual(reloaded.recent()[0]['when'], '2026-12-24T09:30:00')
        self.assertEqual(reloaded.thumbnail_for(self.key), r'C:\thumbs\footing.png')
        self.assertFalse(os.path.exists(self.path + '.tmp'))

    def test_save_overwrites_an_existing_file(self):
        store = self.new_store()
        store.add_tag(self.key, 'one')
        store.save()
        store.add_tag(self.key, 'two')
        store.save()
        self.assertEqual(self.new_store().tags_for(self.key), ['one', 'two'])

    def test_non_ascii_tags_survive_save_and_load(self):
        # COMPAT: IronPython's json failed on non-ASCII text in ASCII-only
        # mode (found with a degree sign in the family details cache).
        store = self.new_store()
        store.add_tag(self.key, u'45\u00b0 b\u00e9ton')
        self.assertTrue(store.save())
        self.assertEqual(self.new_store().tags_for(self.key),
                         [u'45\u00b0 b\u00e9ton'])

    def test_tags_are_case_insensitive_and_counted(self):
        store = self.new_store()
        other = drafting('Other', 'uid-2').key
        self.assertEqual(store.add_tag(self.key, 'Steel'), 'Steel')
        store.add_tag(self.key, 'steel')
        store.add_tag(other, 'STEEL')
        self.assertEqual(store.add_tag(self.key, '   '), '')
        self.assertEqual(store.tags_for(self.key), ['Steel'])
        self.assertEqual(store.all_tags(), [('Steel', 2)])
        self.assertTrue(store.remove_tag(self.key, 'STEEL'))
        self.assertEqual(store.tags_for(self.key), [])
        self.assertFalse(store.remove_tag(self.key, 'steel'))

    def test_normalize_tag_limits_length(self):
        self.assertEqual(len(normalize_tag('x' * 100)), 40)
        self.assertEqual(normalize_tag(None), '')

    def test_favorites_toggle(self):
        store = self.new_store()
        self.assertTrue(store.toggle_favorite(self.key))
        self.assertFalse(store.toggle_favorite(self.key))
        self.assertEqual(store.favorites(), [])

    def test_recent_moves_repeats_to_front_and_is_capped(self):
        store = self.new_store()
        for index in range(MAX_RECENT + 5):
            store.record_recent('key-{}'.format(index), 'load')
        store.record_recent('key-10', 'place')
        recent = store.recent()
        self.assertEqual(len(recent), MAX_RECENT)
        self.assertEqual(recent[0]['key'], 'key-10')
        self.assertEqual([e['key'] for e in recent].count('key-10'), 1)
        self.assertEqual(len(store.recent(limit=3)), 3)

    def test_custom_thumbnail_requires_a_path_and_can_be_cleared(self):
        store = self.new_store()
        with self.assertRaises(ValueError):
            store.set_custom_thumbnail(self.key, '')
        store.set_custom_thumbnail(self.key, 'a.png')
        self.assertTrue(store.clear_custom_thumbnail(self.key))
        self.assertFalse(store.clear_custom_thumbnail(self.key))
        self.assertIsNone(store.thumbnail_for(self.key))

    def write_raw(self, text):
        os.makedirs(os.path.dirname(self.path))
        with io.open(self.path, 'w', encoding='utf-8') as handle:
            handle.write(text)

    def test_corrupt_file_is_moved_aside_and_a_new_store_starts(self):
        self.write_raw('{not json')
        store = self.new_store()
        self.assertEqual(store.favorites(), [])
        self.assertFalse(store.read_only)
        self.assertEqual(len(store.warnings), 1)
        self.assertTrue(os.path.exists(self.path + '.corrupt-20261224-093000'))
        self.assertFalse(os.path.exists(self.path))

    def test_newer_schema_is_read_only_and_never_overwritten(self):
        future = {'schema_version': SCHEMA_VERSION + 1, 'favorites': [self.key],
                  'future_field': True}
        self.write_raw(json.dumps(future))
        store = self.new_store()
        self.assertTrue(store.read_only)
        self.assertTrue(store.is_favorite(self.key))
        store.set_favorite('another')
        self.assertFalse(store.save())
        with io.open(self.path, encoding='utf-8') as handle:
            self.assertTrue(json.load(handle)['future_field'])

    def test_partial_or_malformed_fields_are_tolerated(self):
        self.write_raw(json.dumps({
            'schema_version': SCHEMA_VERSION,
            'tags': {self.key: ['a', '', 'a', 'B'], 'bad': 'not-a-list'},
            'favorites': [self.key, self.key],
            'recent': ['junk', {'key': self.key, 'action': 'load'}],
            'custom_thumbnails': {self.key: ''},
        }))
        store = self.new_store()
        self.assertEqual(store.tags_for(self.key), ['a', 'B'])
        self.assertEqual(store.tags_for('bad'), [])
        self.assertEqual(store.favorites(), [self.key])
        self.assertEqual(len(store.recent()), 1)
        self.assertIsNone(store.thumbnail_for(self.key))


if __name__ == '__main__':
    unittest.main()
