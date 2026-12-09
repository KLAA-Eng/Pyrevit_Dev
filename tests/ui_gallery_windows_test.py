"""Contracts for safe real-XAML preview adapters without a Revit dependency."""
import ast
import os
import sys
import types
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'lib'))

from ui_gallery import windows


class Event(object):
    def __iadd__(self, handler):
        return self


class Control(object):
    def __init__(self):
        self.Text = ''
        self.PreviewKeyDown = Event()
        self.LostKeyboardFocus = Event()
        self.Click = Event()
        self.IsReadOnly = False
        self.Content = ''
        self.ItemsSource = []
        self.Children = []
        self.IsEnabled = True
        self.IsChecked = False
        self.SelectedItem = None

    def ScrollIntoView(self, item):
        self.scrolled_item = item


class Resources(dict):
    def __init__(self):
        self.MergedDictionaries = self

    def Add(self, value):
        pass

    def __getitem__(self, key):
        return object()


class HostControl(Control):
    def __new__(cls, *args, **kwargs):
        instance = object.__new__(cls)
        instance.Resources = Resources()
        instance.Content = Control()
        return instance

    def __init__(self):
        self.Resources = Resources()

    def ShowDialog(self):
        pass

    def Close(self):
        self.closed = True


def host_modules(alerts):
    """Small host fake executes adapters against actual XAML-named controls."""
    def module(**values):
        result = types.ModuleType('fixture')
        result.__dict__.update(values)
        return result

    def load(control, path):
        root = ElementTree.parse(path).getroot()
        control.Height = float(root.attrib.get('Height', 400))
        control.MinHeight = float(root.attrib.get('MinHeight', 0))
        for element in root.iter():
            name = element.attrib.get('{http://schemas.microsoft.com/winfx/2006/xaml}Name')
            if name:
                widget = Control()
                widget.Text = element.attrib.get('Text', '')
                setattr(control, name, widget)

    def load_shell(control, path, title, version=None, navigate=None):
        # The shared shell's real resource/template/event bindings run in the WPF probe.
        load(control, path)
        control.Title = title
        control._kla_chrome = module(hide_footer=lambda: None)

    class Bitmap(object):
        def BeginInit(self):
            pass

        def EndInit(self):
            pass

        def Freeze(self):
            pass

    brushes = module(**dict((key, key) for key in (
        'Goldenrod', 'MediumSeaGreen', 'DodgerBlue', 'Orange', 'SeaGreen', 'MediumPurple')))
    return {
        'GUI.window_chrome': module(load_window=load_shell, fit_window_height=lambda window: window.Height),
        'pyrevit': module(forms=module(alert=lambda *a, **k: alerts.append((a, k)))),
        'wpf': module(LoadComponent=load),
        'System': module(Uri=lambda *a: a, UriKind=module(Absolute='absolute')),
        'System.Windows': module(ResourceDictionary=Resources,
                                  Visibility=module(Visible='visible', Collapsed='collapsed'),
                                  Window=HostControl),
        'System.Windows.Controls': module(Grid=module(GetRow=lambda child: 1),
                                           UserControl=HostControl),
        'System.Windows.Input': module(MouseButtonState=module(Pressed='pressed')),
        'System.Windows.Media': module(Brushes=brushes,
                                       Color=module(FromRgb=lambda *rgb: rgb),
                                       SolidColorBrush=lambda color: color),
        'System.Windows.Media.Imaging': module(BitmapImage=Bitmap,
                                                BitmapCacheOption=module(OnLoad='load'),
                                                BitmapCreateOptions=module(IgnoreImageCache='ignore')),
    }


class GalleryWindowTests(unittest.TestCase):
    def test_shared_family_has_a_reviewed_preview_adapter(self):
        self.assertTrue(windows.supports('dialog-selection'))
        self.assertFalse(windows.supports('dialog-unreviewed'))

    def test_shared_range_controls_open_only_the_reviewed_smoke_window(self):
        from ui_gallery.registry import gallery_entries, matching_entries

        matches = matching_entries(gallery_entries(ROOT, {}), 'Shared NumberBox, Slider and ProgressBar')
        self.assertEqual(1, len(matches))
        entry = matches[0]
        self.assertEqual('ui-gallery-shared-range-controls', entry['id'])
        self.assertTrue(entry['can_launch'])
        self.assertEqual(['Normal'], entry['states'])
        self.assertEqual(windows.source_path(ROOT, windows.SOURCES[entry['id']]), entry['source_path'])

        with self.assertRaises(ValueError):
            windows.create_custom(ROOT, entry, 'Disabled')

        alerts = []
        with patch.dict(sys.modules, host_modules(alerts)):
            window = windows.create_custom(ROOT, dict(entry, relative_path='unreviewed.xaml'))
        self.assertTrue(hasattr(window, '_kla_chrome'))
        self.assertEqual('100%', window.number_box.Text)
        self.assertTrue(hasattr(window, 'preview_scale'))
        self.assertTrue(hasattr(window, 'sheet_progress'))
        self.assertTrue(hasattr(window, 'reference_progress'))
        self.assertEqual([], alerts)

    def test_family_launch_returns_shared_result_for_resolved_selection(self):
        entry = dict(id='dialog-selection', title='Selection', variants=[
            dict(id='dialog-list-single', label='List Single')])
        class Window(object):
            result = type('Result', (), {'action': 'accept'})()
            def ShowDialog(self):
                pass
        with patch.object(windows, 'create_custom', return_value=Window()) as factory:
            result = windows.launch_custom('', entry)
        self.assertEqual('Fictional dialog result: accept.', result)
        self.assertEqual('dialog-list-single', factory.call_args[0][1]['id'])

    def test_message_severity_states_do_not_open_other_window_families(self):
        for identity in ('template-options', 'dialog-list-single'):
            for state in ('Warning', 'Success'):
                with self.assertRaises(ValueError):
                    windows.create_custom(ROOT, {'id': identity}, state)

    def test_sheet_review_is_rejected_by_the_gallery_dispatcher(self):
        launcher = {'id': 'kla-sheet-review-preview'}
        with self.assertRaises(ValueError) as caught:
            windows.launch_custom(ROOT, launcher)
        self.assertIn('No reviewed custom preview adapter', str(caught.exception))

    def test_compiled_windows_fail_before_loading_any_host_modules(self):
        for identifier in windows.DEFERRED_IDS:
            with self.assertRaises(ValueError) as caught:
                windows.launch_custom(ROOT, {'id': identifier})
            self.assertIn('deferred', str(caught.exception).lower())

    def test_path_alias_resolves_development_and_release_tabs(self):
        path = windows.source_path(ROOT, 'KL&A Tools.tab/03 Core Tools.panel/'
                                  'ViewRange.pushbutton/MainWindow.xaml')
        self.assertTrue(os.path.isfile(path))
        with self.assertRaises(ValueError):
            windows.source_path(ROOT, '../outside.xaml')

    def test_adapter_has_handlers_for_every_allowed_source(self):
        with open(os.path.join(ROOT, 'lib', 'ui_gallery', 'windows.py'),
                  encoding='utf-8') as stream:
            tree = ast.parse(stream.read())
        with open(os.path.join(ROOT, 'lib', 'ui_gallery', 'templates.py'), encoding='utf-8') as stream:
            tree.body.extend(ast.parse(stream.read()).body)
        with open(os.path.join(ROOT, 'lib', 'GUI', 'dialogs', 'windows.py'), encoding='utf-8') as stream:
            tree.body.extend(ast.parse(stream.read()).body)
        with open(os.path.join(ROOT, 'lib', 'GUI', 'dialogs', 'command_switch_window.py'), encoding='utf-8') as stream:
            tree.body.extend(ast.parse(stream.read()).body)
        with open(os.path.join(ROOT, 'lib', 'GUI', 'dialogs', 'rename_window.py'), encoding='utf-8') as stream:
            tree.body.extend(ast.parse(stream.read()).body)
        with open(os.path.join(ROOT, 'lib', 'GUI', 'dialogs', 'choice_window.py'), encoding='utf-8') as stream:
            tree.body.extend(ast.parse(stream.read()).body)
        methods = {node.name for node in ast.walk(tree)
                   if isinstance(node, ast.FunctionDef)}
        events = {'Click', 'Checked', 'Unchecked', 'MouseDown', 'TextChanged',
                  'PreviewTextInput', 'RequestNavigate', 'Expanded', 'Collapsed', 'SizeChanged',
                  'PreviewKeyDown', 'KeyDown', 'SelectionChanged', 'PreviewMouseDown',
                  'PreviewMouseLeftButtonUp', 'PreviewMouseMove', 'MouseDoubleClick'}
        for relative in list(windows.SOURCES.values()) + [
                'lib/GUI/_future/match/clipboard_content.xaml',
                'lib/GUI/_future/match/clipboard_recall_content.xaml']:
            path = windows.source_path(ROOT, relative)
            if not os.path.isfile(path):
                continue
            for element in ElementTree.parse(path).iter():
                for name, value in element.attrib.items():
                    if name in events:
                        self.assertIn(value, methods, '{}: {}'.format(relative, value))

    def test_adapters_do_not_import_production_commands_or_clipboard(self):
        with open(os.path.join(ROOT, 'lib', 'ui_gallery', 'windows.py'),
                  encoding='utf-8') as stream:
            tree = ast.parse(stream.read())
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imports.append(node.module or '')
        self.assertNotIn('match.clipboard', imports)
        self.assertNotIn('GUI._future.match.clipboard', imports)
        self.assertNotIn('GUI.SelectFromDict', imports)
        self.assertFalse(any('steel_weight' in name or 'revit_batch' in name
                             for name in imports))
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
        names = [node.func.attr for node in calls if isinstance(node.func, ast.Attribute)]
        self.assertNotIn('load_source', names)
        self.assertNotIn('Start', names)

    def test_all_existing_adapters_construct_with_each_state_using_named_xaml_controls(self):
        from ui_gallery.scenarios import STATES
        alerts = []
        with patch.dict(sys.modules, host_modules(alerts)):
            for identifier, relative in windows.SOURCES.items():
                if identifier == 'ui-gallery-shared-range-controls':
                    # The dedicated test covers this Normal-only preview.
                    continue
                # The new reusable dialogs run in the real IronPython/WPF probe;
                # this older control fake models the legacy Gallery adapters only.
                if identifier in windows.DIALOG_FILES or identifier in windows.TOOL_RENAME_DIALOGS:
                    continue
                if not os.path.isfile(windows.source_path(ROOT, relative)):
                    continue
                for state in STATES:
                    preview = windows.create_custom(ROOT, {'id': identifier, 'title': identifier}, state)
                    self.assertEqual(state, preview.preview_state)
        self.assertEqual([], alerts)

    def test_selection_and_exports_are_local_simulations(self):
        alerts = []
        with patch.dict(sys.modules, host_modules(alerts)):
            preview = windows.create_custom(ROOT, {'id': 'kla-steel-psf'}, 'Normal')
            preview.button_select_none(None, None)
            self.assertFalse(any(row.IsChecked for row in preview._items))
            preview.textbox_filter.Text = 'Foundation'
            preview.text_filter_updated(None, None)
            preview.button_select_all(None, None)
            self.assertEqual(1, sum(row.IsChecked for row in preview._items))
            preview.button_initialize_csv(None, None)
            self.assertIn('No folder picker or file write', preview.preview_result)

    def test_find_replace_previews_use_the_shared_rename_factory(self):
        from ui_gallery import dialogs
        from ui_gallery.scenarios import STATES
        sentinel = object()
        for tool, family in windows.TOOL_RENAME_DIALOGS.items():
            for state in STATES:
                with patch.object(dialogs, 'create_dialog', return_value=sentinel) as factory:
                    preview = windows.create_custom(ROOT, {'id': tool, 'title': 'Tool'}, state)
                self.assertIs(sentinel, preview)
                self.assertEqual(family, factory.call_args.args[0]['id'])
                self.assertEqual('Tool', factory.call_args.args[0]['title'])
                self.assertEqual(state, factory.call_args.args[1])

    def test_recall_retains_shell_and_uses_safe_real_content_adapter(self):
        alerts = []
        with patch.dict(sys.modules, host_modules(alerts)):
            preview = windows.create_custom(ROOT, {'id': 'kla-match-properties-recall'})
            content = preview.content_host.Content
            self.assertIsNot(preview.Content, content)
            self.assertEqual('PreviewRecallContent', type(content).__name__)
            content.search_tb.Text = 'Existing'
            content.search_changed(None, None)
            self.assertEqual(1, len(content.paramListView.ItemsSource))
            content.paste_single(None, None)
            self.assertEqual(1, len(alerts))

    def test_duplicate_simulation_uses_entered_names_numbers_and_options(self):
        with patch.dict(sys.modules, host_modules([])):
            preview = windows.create_custom(ROOT, {'id': 'kla-duplicate-sheets'})
            preview.UI_sheet_name_prefix.Text = 'Changed - '
            preview.UI_sheet_number_prefix.Text = 'New-'
            preview.UI_checkbox_views.IsChecked = True
            preview.button_run(None, None)
            self.assertIn('Changed - ', preview.preview_result)
            self.assertIn('New-**S101', preview.preview_result)
            self.assertIn('Included: views', preview.preview_result)

    def test_rename_family_states_seed_visible_empty_invalid_and_long_fields(self):
        groups = {
            'kla-duplicate-sheets': 'UI_sheet_name_',
        }
        with patch.dict(sys.modules, host_modules([])):
            for identifier, prefix in groups.items():
                empty = windows.create_custom(ROOT, {'id': identifier}, 'Empty')
                self.assertEqual('', getattr(empty, prefix + 'find').Text, identifier)
                self.assertEqual('', getattr(empty, prefix + 'replace').Text, identifier)
                error = windows.create_custom(ROOT, {'id': identifier}, 'Error')
                self.assertEqual('', getattr(error, prefix + 'find').Text, identifier)
                self.assertNotEqual('', getattr(error, prefix + 'replace').Text, identifier)
                long = windows.create_custom(ROOT, {'id': identifier}, 'Long content')
                self.assertGreater(len(getattr(long, prefix + 'prefix').Text), 100, identifier)

    def test_duplicate_error_state_rejects_the_seeded_invalid_naming_fields(self):
        alerts = []
        with patch.dict(sys.modules, host_modules(alerts)):
            preview = windows.create_custom(ROOT, {'id': 'kla-duplicate-sheets'}, 'Error')
            preview.button_run(None, None)
            self.assertIn('Enter Find text', preview.preview_result)
            self.assertTrue(alerts[-1][1]['warn_icon'])

    def test_duplicate_checks_view_title_and_number_naming_requests(self):
        with patch.dict(sys.modules, host_modules([])):
            for prefix in ('UI_view_', 'UI_sheet_name_', 'UI_sheet_number_'):
                preview = windows.create_custom(ROOT, {'id': 'kla-duplicate-sheets'})
                getattr(preview, prefix + 'find').Text = ''
                getattr(preview, prefix + 'replace').Text = 'Invalid without Find'
                preview.button_run(None, None)
                self.assertIn('Enter Find text', preview.preview_result, prefix)


if __name__ == '__main__':
    unittest.main()
