"""Static checks for the bundle starter catalog and reference tab."""

from pathlib import Path, PurePosixPath
import re
import unittest
from urllib.parse import unquote
from xml.etree import ElementTree


EXAMPLES = Path(__file__).resolve().parents[1] / 'examples'
CATALOG = EXAMPLES / '_Templates' / 'README.md'
CATALOG_HEADER = (
    '| Type | pyRevit profile | Allowed parent | Teaching payload | '
    'Generic starter |'
)
UI_TYPES = {'.tab', '.panel', '.pulldown', '.stack', '.splitbutton', '.splitpushbutton'}
BASELINE_TYPES = UI_TYPES | {
    '.pushbutton', '.urlbutton', '.smartbutton', '.combobox',
    '.panelbutton', '.nobutton', '.content', '.invokebutton', '.linkbutton',
}
VERSIONED_TYPES = {'.checkbox'}
BUNDLE_FILES = ('README.md', 'AGENTS.md', 'SPEC.md', 'bundle.yaml')


class BundleTrainingTests(unittest.TestCase):
    def read_catalog(self):
        self.assertTrue(CATALOG.is_file(), 'Bundle training catalog is missing')
        lines = CATALOG.read_text(encoding='utf-8').splitlines()
        self.assertIn(CATALOG_HEADER, lines)
        entries = {}
        for index, header in enumerate(lines):
            if header != CATALOG_HEADER:
                continue
            for line in lines[index + 2:]:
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
        if bundle_type in UI_TYPES:
            group = 'UI'
        elif bundle_type in ('.combobox', '.checkbox'):
            group = 'Ribbon Controls'
        else:
            group = 'Commands'
        self.assertEqual(path.parts[:2], ('_Templates', group))
        self.assertNotIn('..', path.parts)
        self.assertNotIn('\\', value)
        self.assertEqual(path.suffix, bundle_type)

    def read_path_link(self, cell):
        link = re.fullmatch(r'\[`([^`]+)`\]\(([^)]+)\)', cell)
        self.assertIsNotNone(link, cell)
        path, target = link.groups()
        self.assertEqual((CATALOG.parent / unquote(target)).resolve(),
                         (EXAMPLES / path / 'README.md').resolve())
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
        starters = {EXAMPLES / self.read_path_link(cells[-1])
                    for cells in self.read_catalog().values()}
        for group in ('UI', 'Commands'):
            starters.update(path for path in (CATALOG.parent / group).iterdir()
                            if path.is_dir())
        for path in sorted(starters):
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
        tab = EXAMPLES / 'Example.tab'
        panels = sorted(path.name for path in tab.iterdir()
                        if path.is_dir() and path.name.endswith('.panel'))
        self.assertEqual(panels, ['example.panel'])
        self.assertEqual(self.read_layout(tab), ['example'])
        for container in (tab, tab / 'example.panel'):
            for filename in BUNDLE_FILES:
                with self.subTest(container=container, filename=filename):
                    self.assertTrue((container / filename).is_file())

    def test_example_panel_shows_all_bundle_types_in_layout(self):
        tab = EXAMPLES / 'Example.tab'
        panel = tab / 'example.panel'
        layouts = {
            panel: [
                'Model Summary.pushbutton', 'Model Checks.pushbutton',
                'Run Dynamo Graph.pushbutton', 'Review Mode.combobox',
                'Show Details.checkbox', 'Review Tools.stack',
                'Add-in Commands.splitpushbutton', 'Panel Settings.panelbutton',
            ],
            panel / 'Review Tools.stack': [
                'Review Toggle.smartbutton', 'References.pulldown',
                'Reports.splitbutton',
            ],
            panel / 'Review Tools.stack' / 'References.pulldown': [
                'Open pyRevit Guide.urlbutton', 'Place Lumber Family.content',
            ],
            panel / 'Review Tools.stack' / 'Reports.splitbutton': [
                'Wall Report.pushbutton', 'Sheet Report.pushbutton',
            ],
            panel / 'Add-in Commands.splitpushbutton': [
                'Run Bundled Command.invokebutton', 'Run Loaded Command.linkbutton',
            ],
        }
        visible_types = {tab.suffix, panel.suffix}
        for container, expected in layouts.items():
            with self.subTest(container=container):
                children = {path.name for path in container.iterdir() if path.is_dir()}
                if container == panel:
                    children -= {'_Legacy', 'Find Review Tools.nobutton'}
                self.assertEqual(children, set(expected))
                self.assertEqual(self.read_layout(container),
                                 [Path(name).stem for name in expected])
                for name in expected:
                    for filename in BUNDLE_FILES:
                        self.assertTrue((container / name / filename).is_file(),
                                        '{} is missing {}'.format(container / name, filename))
                    visible_types.add(Path(name).suffix)

        search_command = panel / 'Find Review Tools.nobutton'
        for filename in (*BUNDLE_FILES, 'script.py'):
            self.assertTrue((search_command / filename).is_file())
        self.assertTrue((panel / 'Model Checks.pushbutton' / 'config.py').is_file())
        self.assertTrue((panel / 'Run Dynamo Graph.pushbutton' / 'script.dyn').is_file())
        self.assertTrue((panel / '_Legacy').is_dir())
        self.assertEqual(visible_types | {'.nobutton'}, BASELINE_TYPES | VERSIONED_TYPES)

    def test_all_snippet_topics_are_indexed(self):
        snippets = EXAMPLES / '_Snippets'
        index = (snippets / 'README.md').read_text(encoding='utf-8')
        topics = {'pyRevit_Template.py', 'Filtered_Element_Collector.py',
                  'API_Selection.py', 'API_Parameters.py', 'API_Transactions.py',
                  'Create_Elements.py', 'C#_to_Python.py', 'WPF_Form.py'}
        self.assertEqual({path.name for path in snippets.glob('*.py')}, topics)
        for name in topics:
            with self.subTest(topic=name):
                row, = [line for line in index.splitlines() if '(' + name + ')' in unquote(line)]
                self.assertIn('https://learnrevitapi.com/resources/code-samples/', row)
                self.assertIn('https://app.notion.com/p/', row)
        self.assertIn('(wpf_form.xaml)', index)
        window = ElementTree.parse(snippets / 'wpf_form.xaml').getroot()
        self.assertEqual(window.tag, '{http://schemas.microsoft.com/winfx/2006/xaml/presentation}Window')
