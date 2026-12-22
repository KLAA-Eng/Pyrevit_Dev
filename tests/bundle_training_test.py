"""Static checks for the pyRevit bundle training catalog and delivered bundles."""

from pathlib import Path, PurePosixPath
import unittest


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
DELIVERED_STARTERS = {'.tab', '.panel', '.pushbutton'}
DELIVERED_EXAMPLES = {'.tab', '.panel', '.pushbutton'}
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
        value = self.read_code_cell(cell)
        path = PurePosixPath(value)
        self.assertEqual(path.as_posix(), value)
        self.assertEqual(path.parts[:1], (root,))
        self.assertNotIn('..', path.parts)
        self.assertNotIn('\\', value)
        self.assertEqual(path.suffix, bundle_type)
        if root == 'Example.tab':
            self.assertFalse(any(part.startswith(('.', '_')) for part in path.parts))

    def test_catalog_lists_the_approved_bundle_types_and_profiles(self):
        entries = self.read_catalog()
        self.assertEqual(set(entries), BASELINE_TYPES | {'.checkbox'})

        for bundle_type, cells in entries.items():
            with self.subTest(bundle_type=bundle_type):
                profile, parent, payload, starter, example = cells
                expected_profile = '7.2.0+' if bundle_type == '.checkbox' else '7.0 baseline'
                self.assertEqual(profile, expected_profile)
                self.assertTrue(parent)
                self.assertTrue(payload)
                self.assert_bundle_path(starter, '_Templates', bundle_type)
                self.assert_bundle_path(example, 'Example.tab', bundle_type)

    def test_delivered_bundles_include_the_document_trio_and_metadata(self):
        entries = self.read_catalog()
        for column, registered_types in ((3, DELIVERED_STARTERS), (4, DELIVERED_EXAMPLES)):
            for bundle_type in sorted(registered_types):
                path = BUNDLES / self.read_code_cell(entries[bundle_type][column])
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

    def test_first_slice_registers_the_exact_child_folder_stems(self):
        catalog = self.read_catalog()
        tab, panel, command = (
            BUNDLES / self.read_code_cell(catalog[bundle_type][4])
            for bundle_type in ('.tab', '.panel', '.pushbutton')
        )
        for parent, child in ((tab, panel), (panel, command)):
            with self.subTest(parent=parent, child=child):
                self.assertEqual(child.parent, parent)
                self.assertIn(child.name, {path.name for path in parent.iterdir() if path.is_dir()})
                self.assertIn(child.stem, self.read_layout(parent))
