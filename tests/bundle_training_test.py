"""Static checks for the bundle starter catalog and reference tab."""

from pathlib import Path, PurePosixPath
import re
import unittest
from urllib.parse import unquote
from xml.etree import ElementTree


BUNDLES = Path(__file__).resolve().parents[1] / 'bundles'
CATALOG = BUNDLES / '_Templates' / 'README.md'
CATALOG_HEADER = (
    '| Type | pyRevit profile | Allowed parent | Teaching payload | '
    'Generic starter |'
)
BASELINE_TYPES = {
    '.tab', '.panel', '.pushbutton', '.urlbutton', '.pulldown', '.stack',
    '.splitbutton', '.splitpushbutton', '.smartbutton', '.combobox',
    '.panelbutton', '.nobutton', '.content', '.invokebutton', '.linkbutton',
}
VERSIONED_TYPES = {'.checkbox'}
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
            self.assertEqual(len(cells), 5, line)
            bundle_type = self.read_code_cell(cells[0])
            self.assertNotIn(bundle_type, entries, 'Duplicate catalog type')
            entries[bundle_type] = cells[1:]
        return entries

    def read_code_cell(self, cell):
        self.assertRegex(cell, r'^`[^`]+`$')
        return cell[1:-1]

    def assert_starter_path(self, cell, bundle_type):
        value = self.read_path_link(cell)
        path = PurePosixPath(value)
        self.assertEqual(path.as_posix(), value)
        self.assertEqual(path.parts[:1], ('_Templates',))
        self.assertNotIn('..', path.parts)
        self.assertNotIn('\\', value)
        self.assertEqual(path.suffix, bundle_type)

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
                profile, parent, payload, starter = cells
                expected_profile = '7.2.0+' if bundle_type == '.checkbox' else '7.0 baseline'
                self.assertEqual(profile, expected_profile)
                self.assertTrue(parent)
                self.assertTrue(payload)
                self.assert_starter_path(starter, bundle_type)

    def test_every_catalog_type_has_a_complete_starter(self):
        for _, _, _, starter in self.read_catalog().values():
            path = BUNDLES / self.read_path_link(starter)
            for filename in BUNDLE_FILES:
                with self.subTest(path=path, filename=filename):
                    self.assertTrue((path / filename).is_file())

    def read_layout(self, parent):
        """Read the plain block sequence used by the tab and panel's container YAML."""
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

    def test_example_tab_has_one_reference_panel(self):
        tab = BUNDLES / 'Example.tab'
        panels = sorted(path.name for path in tab.iterdir()
                        if path.is_dir() and path.name.endswith('.panel'))
        self.assertEqual(panels, ['example.panel'])
        self.assertEqual(self.read_layout(tab), ['example'])
        self.assertEqual(self.read_layout(tab / 'example.panel'), [])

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
