from __future__ import print_function

import os
import sys
import unittest


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from lib.ui_gallery.launchers import gallery_launchers, launcher_by_id
from lib.ui_gallery.catalog import catalog_xaml_sources
from lib.ui_gallery.registry import gallery_entries


def canonical_path(path):
    """Compare launcher identities across the development/production tab rename."""
    prefix = 'KL&A Tools_dev.tab/'
    return 'KL&A Tools.tab/' + path[len(prefix):] if path.startswith(prefix) else path


class UiGalleryLaunchersTests(unittest.TestCase):
    def test_catalogs_supported_dialog_launchers(self):
        launchers = gallery_launchers()
        launcher_ids = [launcher['id'] for launcher in launchers]

        self.assertEqual(sorted(launcher_ids), launcher_ids)
        self.assertEqual(len(launcher_ids), len(set(launcher_ids)))
        self.assertIn('pyrevit-select-list', launcher_ids)
        self.assertIn('pyrevit-command-switch', launcher_ids)
        self.assertNotIn('kla-select-from-dict', launcher_ids)
        self.assertNotIn('template-selection', launcher_ids)
        self.assertNotIn('template-message', launcher_ids)
        self.assertIn('kla-compiled-alert', launcher_ids)
        self.assertNotIn('kla-custom-alert', launcher_ids)
        self.assertIn('kla-family-studio', launcher_ids)
        self.assertTrue(all('template-' + name in launcher_ids for name in ('options', 'review')))
        self.assertNotIn('template-form', launcher_ids)
        self.assertIn('kla-steel-psf', launcher_ids)
        self.assertIn('kla-find-replace-views', launcher_ids)
        self.assertIn('kla-find-replace-sheets', launcher_ids)
        self.assertNotIn('kla-legacy-rename-views', launcher_ids)
        self.assertNotIn('kla-legacy-rename-sheets', launcher_ids)
        self.assertNotIn('kla-find-replace-views-proto', launcher_ids)
        self.assertNotIn('kla-find-replace-sheets-proto', launcher_ids)
        self.assertIn('kla-duplicate-sheets', launcher_ids)
        self.assertIn('kla-view-range', launcher_ids)
        self.assertIn('kla-startup-importer-source-picker', launcher_ids)
        self.assertIn('kla-startup-importer-review', launcher_ids)
        self.assertIn('kla-startup-importer-blocking-issues', launcher_ids)
        self.assertIn('pyrevit-ask-for-color', launcher_ids)
        self.assertIn('pyrevit-pick-file', launcher_ids)
        self.assertIn('pyrevit-pick-folder', launcher_ids)
        self.assertIn('pyrevit-progress-bar', launcher_ids)
        self.assertIn('pyrevit-show-balloon', launcher_ids)
        self.assertIn('pyrevit-select-open-docs', launcher_ids)
        self.assertIn('pyrevit-select-parameters', launcher_ids)
        self.assertIn('pyrevit-select-revisions', launcher_ids)
        self.assertIn('pyrevit-select-sheets', launcher_ids)
        self.assertIn('pyrevit-select-views', launcher_ids)
        self.assertIn('pyrevit-warning-bar', launcher_ids)
        self.assertTrue(all('relative_path' in launcher for launcher in launchers))
        self.assertTrue(all('called_by' in launcher for launcher in launchers))
        self.assertTrue(all('can_launch' in launcher for launcher in launchers))
        self.assertTrue(all('sample_data_label' in launcher for launcher in launchers))
        self.assertTrue(all(launcher['called_by'] for launcher in launchers))
        by_id = dict((launcher['id'], launcher) for launcher in launchers)
        self.assertEqual('lib/GUI/dialogs/RenameDialog.xaml',
                         by_id['kla-find-replace-views']['relative_path'])
        self.assertEqual('lib/GUI/dialogs/RenameDialog.xaml',
                         by_id['kla-find-replace-sheets']['relative_path'])

    def test_seeded_claim_only_applies_to_seeded_previews(self):
        launchers = gallery_launchers()
        by_id = dict((launcher['id'], launcher) for launcher in launchers)

        self.assertTrue(by_id['kla-duplicate-sheets']['uses_seed_data'])
        self.assertEqual('Seeded sample data', by_id['kla-duplicate-sheets']['sample_data_label'])
        self.assertFalse(by_id['ui-gallery-preview-fixture']['uses_seed_data'])
        self.assertEqual('Static fixture', by_id['ui-gallery-preview-fixture']['sample_data_label'])
        self.assertFalse(by_id['pyrevit-select-views']['uses_seed_data'])
        self.assertFalse(by_id['pyrevit-select-views']['can_launch'])
        self.assertEqual('Host/model data required',
                         by_id['pyrevit-select-views']['sample_data_label'])
        self.assertFalse(by_id['kla-family-studio']['can_launch'])
        self.assertEqual('Compiled Revit host required',
                         by_id['kla-family-studio']['sample_data_label'])
        for launcher_id in ('kla-keynotes-edit-record', 'kla-keynotes-manager',
                            'kla-keynotes-paste-preview'):
            row = by_id[launcher_id]
            self.assertFalse(row['uses_seed_data'])
            self.assertFalse(row['can_launch'])
            self.assertEqual('Host/model data required', row['sample_data_label'])

    def test_keynotes_windows_are_cataloged_without_preview_states(self):
        by_id = dict((row['id'], row) for row in gallery_entries(PROJECT_ROOT, {}))
        for launcher_id in ('kla-keynotes-edit-record', 'kla-keynotes-manager',
                            'kla-keynotes-paste-preview'):
            row = by_id[launcher_id]
            self.assertTrue(row['source_path'])
            self.assertFalse(row['can_launch'])
            self.assertEqual([], row['states'])
            self.assertEqual('Host/model data required', row['preview_status'])
            self.assertTrue(row['unavailable_reason'])

    def test_sheet_review_has_no_registered_launcher(self):
        self.assertIsNone(launcher_by_id('kla-sheet-review-preview'))

    def test_all_repository_window_xaml_files_are_accounted_for(self):
        launchers = gallery_entries(PROJECT_ROOT, {})
        launcher_paths = set(
            canonical_path(launcher['relative_path'])
            for launcher in launchers
            if launcher['relative_path']
        )
        window_paths = set(
            canonical_path(entry['relative_path'])
            for entry in catalog_xaml_sources(PROJECT_ROOT)
            if entry['root_kind'] == 'Window'
        )

        self.assertEqual(sorted(window_paths), sorted(launcher_paths))

    def test_non_window_xaml_files_stay_catalog_only(self):
        entries = catalog_xaml_sources(PROJECT_ROOT)
        non_window_paths = set(
            canonical_path(entry['relative_path'])
            for entry in entries
            if entry['root_kind'] in ('Page', 'UserControl', 'ResourceDictionary')
        )
        launcher_paths = set(
            canonical_path(launcher['relative_path'])
            for launcher in gallery_entries(PROJECT_ROOT, {})
            if launcher['relative_path']
        )

        self.assertFalse(non_window_paths.intersection(launcher_paths))

    def test_returns_a_copy_and_looks_up_by_id(self):
        launchers = gallery_launchers()
        launchers[0]['title'] = 'Changed by caller'

        self.assertNotEqual('Changed by caller', gallery_launchers()[0]['title'])
        self.assertEqual('pyrevit-select-list', launcher_by_id('pyrevit-select-list')['id'])
        self.assertIsNone(launcher_by_id('not-a-launcher'))


if __name__ == '__main__':
    unittest.main()
