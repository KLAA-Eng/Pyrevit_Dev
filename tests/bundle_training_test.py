"""Static checks for the pyRevit bundle training catalog and delivered bundles."""

from pathlib import Path, PurePosixPath
import re
import unittest
from urllib.parse import unquote
from xml.etree import ElementTree


BUNDLES = Path(__file__).resolve().parents[1] / 'bundles'
CATALOG = BUNDLES / '_Templates' / 'README.md'
CATALOG_HEADER = (
    '| Type | pyRevit profile | Allowed parent | Teaching payload | '
    'Generic starter | Fictional example |'
)
BASELINE_TYPES = {
    '.tab', '.panel', '.pushbutton', '.urlbutton', '.pulldown', '.stack',
    '.splitbutton', '.splitpushbutton', '.smartbutton', '.combobox',
    '.panelbutton', '.nobutton', '.content', '.invokebutton', '.linkbutton',
}
VERSIONED_TYPES = {'.checkbox'}
MENU_TYPES = {'.pulldown', '.splitbutton', '.splitpushbutton'}
MENU_ITEMS = {'.pushbutton', '.smartbutton', '.urlbutton', '.content',
              '.invokebutton', '.linkbutton'}
STACK_ITEMS = MENU_ITEMS | MENU_TYPES | VERSIONED_TYPES
PANEL_ITEMS = STACK_ITEMS | {'.stack', '.combobox', '.panelbutton', '.nobutton'}
CHILD_TYPES = {
    '.tab': {'.panel'},
    '.panel': PANEL_ITEMS,
    '.stack': STACK_ITEMS,
    **dict.fromkeys(MENU_TYPES, MENU_ITEMS),
}
BUNDLE_FILES = ('README.md', 'AGENTS.md', 'SPEC.md', 'bundle.yaml')


class BundleTrainingTests(unittest.TestCase):
    def read_catalog(self):
        self.assertTrue(CATALOG.is_file(), 'Bundle training catalog is missing')
        lines = CATALOG.read_text(encoding='utf-8').splitlines()
        self.assertIn(CATALOG_HEADER, lines)
        first_row = lines.index(CATALOG_HEADER) + 2

        entries = {}
        for line in lines[first_row:]:
            if not line.startswith('| '):
                break
            cells = tuple(cell.strip() for cell in line.strip('|').split('|'))
            self.assertEqual(len(cells), 6, line)
            bundle_type = self.read_code_cell(cells[0])
            self.assertNotIn(bundle_type, entries, 'Duplicate catalog type')
            entries[bundle_type] = cells[1:]
        return entries

    def read_code_cell(self, cell):
        self.assertRegex(cell, r'^`[^`]+`$')
        return cell[1:-1]

    def assert_bundle_path(self, cell, root, bundle_type):
        value = self.read_path_link(cell)
        path = PurePosixPath(value)
        self.assertEqual(path.as_posix(), value)
        self.assertEqual(path.parts[:1], (root,))
        self.assertNotIn('..', path.parts)
        self.assertNotIn('\\', value)
        self.assertEqual(path.suffix, bundle_type)
        if root == 'Example.tab':
            self.assertFalse(any(part.startswith(('.', '_')) for part in path.parts))

    def read_path_link(self, cell):
        link = re.fullmatch(r'\[`([^`]+)`\]\(([^)]+)\)', cell)
        self.assertIsNotNone(link, cell)
        path, target = link.groups()
        self.assertEqual((CATALOG.parent / unquote(target)).resolve(),
                         (BUNDLES / path / 'README.md').resolve())
        return path

    def test_catalog_lists_the_approved_bundle_types_and_profiles(self):
        entries = self.read_catalog()
        self.assertEqual(set(entries), BASELINE_TYPES | VERSIONED_TYPES)

        for bundle_type, cells in entries.items():
            with self.subTest(bundle_type=bundle_type):
                profile, parent, payload, starter, example = cells
                expected_profile = '7.2.0+' if bundle_type == '.checkbox' else '7.0 baseline'
                self.assertEqual(profile, expected_profile)
                self.assertTrue(parent)
                self.assertTrue(payload)
                self.assert_bundle_path(starter, '_Templates', bundle_type)
                self.assert_bundle_path(example, 'Example.tab', bundle_type)

    def test_every_catalog_type_has_a_complete_starter_and_example(self):
        entries = self.read_catalog()
        for cells in entries.values():
            for cell in cells[3:]:
                self.assert_bundle_files(BUNDLES / self.read_path_link(cell))

    def assert_bundle_files(self, path):
        for filename in BUNDLE_FILES:
            with self.subTest(path=path, filename=filename):
                self.assertTrue((path / filename).is_file())

    def read_layout(self, parent):
        """Read the plain block sequence used by the lab's container YAML."""
        source = (parent / 'bundle.yaml').read_text(encoding='utf-8')
        lines = source.splitlines()
        headers = [index for index, line in enumerate(lines) if line.startswith('layout:')]
        self.assertEqual(len(headers), 1, parent)
        start = headers[0]
        if lines[start].strip() == 'layout: []':
            return []
        self.assertEqual(lines[start].strip(), 'layout:', parent)
        entries = []
        for line in lines[start + 1:]:
            if not line.strip() or line.lstrip().startswith('#'):
                continue
            if not line[0].isspace():
                break
            self.assertTrue(line.startswith('  - '), line)
            entries.append(line[4:].strip())
        return entries

    def test_split_groups_declare_their_intended_primary_actions(self):
        panel = BUNDLES / 'Example.tab' / 'Review.panel'
        counts = panel / 'Review Tools.stack' / 'Counts.splitbutton'
        reports = panel / 'View Reports.splitpushbutton'
        self.assertEqual(self.read_layout(counts), ['Count Sheets', 'Count Views'])
        self.assertEqual(self.read_layout(reports), ['Report Active View', 'Report Selection'])

    def test_fictional_layout_resolves_for_both_loader_profiles(self):
        tab = BUNDLES / 'Example.tab'
        known_types = BASELINE_TYPES | VERSIONED_TYPES
        for supported in (BASELINE_TYPES, known_types):
            pending = [tab]
            while pending:
                parent = pending.pop()
                with self.subTest(profile=('7.2+' if supported == known_types else '7.0'),
                                  parent=parent.relative_to(tab)):
                    allowed = CHILD_TYPES.get(parent.suffix, set())
                    children = [path for path in parent.iterdir()
                                if path.is_dir() and path.suffix in known_types
                                and not path.name.startswith(('.', '_'))]
                    self.assertEqual(len(children), len({path.stem for path in children}))
                    self.assertLessEqual({path.suffix for path in children}, allowed)
                    if parent.suffix not in CHILD_TYPES:
                        continue

                    layout = self.read_layout(parent)
                    self.assertEqual(len(layout), len(set(layout)))
                    later = {path.stem for path in children if path.suffix not in supported}
                    visible = {path.stem for path in children
                               if path.suffix in supported and path.suffix != '.nobutton'}
                    self.assertEqual(set(layout) - later, visible)
                    if parent.suffix == '.stack':
                        self.assertIn(len(visible), (2, 3))
                    pending.extend(path for path in children if path.suffix in supported)

    def test_discoverable_fictional_bundles_all_have_the_document_trio(self):
        tab = BUNDLES / 'Example.tab'
        for path in tab.rglob('*'):
            if (path.suffix in BASELINE_TYPES | VERSIONED_TYPES and path.is_dir()
                    and not any(part.startswith(('.', '_')) for part in path.relative_to(tab).parts)):
                self.assert_bundle_files(path)

    def test_all_original_snippet_topics_are_indexed(self):
        snippets = CATALOG.parent / '_Snippets'
        index = (snippets / 'README.md').read_text(encoding='utf-8')
        topics = {'script_starter.py', 'filtered_collection.py', 'selection.py',
                  'views_and_sheets.py', 'parameters.py', 'transactions.py',
                  'create_elements.py', 'translation.py', 'wpf_form.py'}
        self.assertEqual({path.name for path in snippets.glob('*.py')}, topics)
        for name in topics:
            with self.subTest(topic=name):
                row, = [line for line in index.splitlines() if '(' + name + ')' in line]
                self.assertIn('https://learnrevitapi.com/resources/code-samples/', row)
                self.assertIn('https://app.notion.com/p/', row)
        self.assertTrue((snippets / 'translation.cs').is_file())
        window = ElementTree.parse(snippets / 'wpf_form.xaml').getroot()
        self.assertEqual(window.tag, '{http://schemas.microsoft.com/winfx/2006/xaml/presentation}Window')
