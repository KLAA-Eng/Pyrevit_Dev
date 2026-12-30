"""Template contracts of the shared foundation that the WPF probes cannot see on a non-Windows host.

Each check reads the XAML as XML; nothing is rendered. They guard the 2026-10-29 template
correctness pass (orientation-aware scrollbars, a vertically centered Close caption, an
indeterminate checkbox state, a non-reflowing link focus, body-first keyboard order and no
stacked opacity). The shell names its parts klcShell_*, klcHeader_* and klcFooter_*.
"""
import os
import re
import unittest
from xml.etree import ElementTree


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESOURCES = os.path.join(PROJECT_ROOT, 'lib', 'GUI', 'Resources')
P = '{http://schemas.microsoft.com/winfx/2006/xaml/presentation}'
X = '{http://schemas.microsoft.com/winfx/2006/xaml}'


def _read(name):
    with open(os.path.join(RESOURCES, name), 'r', encoding='utf-8') as stream:
        return stream.read()


def _root(name):
    return ElementTree.fromstring(_read(name))


def _style(root, key):
    for style in root.iter(P + 'Style'):
        if style.attrib.get(X + 'Key') == key:
            return style
    raise AssertionError('missing style ' + key)


class FoundationTemplateContracts(unittest.TestCase):
    def test_scrollbar_template_unreverses_its_track_when_horizontal(self):
        root = _root('KLCodeFoundation.xaml')
        bar = next(s for s in root.iter(P + 'Style') if s.attrib.get('TargetType') == 'ScrollBar')
        # One template serves both orientations: the vertical Track is reversed, the Horizontal trigger flips it back.
        tracks = [t.attrib.get('IsDirectionReversed') for t in bar.iter(P + 'Track')]
        self.assertEqual(['true'], tracks)
        triggers = [t for t in bar.iter(P + 'Trigger') if t.attrib.get('Property') == 'Orientation']
        self.assertEqual(['Horizontal'], [t.attrib.get('Value') for t in triggers])
        flips = [(s.attrib.get('TargetName'), s.attrib.get('Property'), s.attrib.get('Value'))
                 for s in triggers[0].iter(P + 'Setter')]
        self.assertEqual([('PART_Track', 'IsDirectionReversed', 'false')], flips)
        # Inspect the scrollbar style alone: the shell template later in the file uses Grid.Row legitimately.
        self.assertEqual([], [node for node in bar.iter() if 'Grid.Row' in node.attrib])

    def test_close_caption_moves_independently_of_the_button(self):
        components = _root('KLCodeComponents.xaml')
        close = _style(components, 'klcButtonClose')
        template = next(node for node in components.findall(P + 'DataTemplate')
                        if node.get(X + 'Key') == 'klcCloseCaption')
        caption = template.find(P + 'AccessText')
        self.assertEqual('{Binding}', caption.get('Text'))
        transform = caption.find(P + 'AccessText.RenderTransform').find(P + 'TranslateTransform')
        self.assertEqual({'Y': '-1.5'}, transform.attrib)
        caption = next(s for s in _style(_root('KLCodeFoundation.xaml'), 'klcFdnButton').iter(P + 'Style')
                       if s.attrib.get('TargetType') == 'AccessText')
        caption_setters = {s.attrib.get('Property'): s.attrib.get('Value') for s in caption.findall(P + 'Setter')}
        self.assertEqual({'TextWrapping': 'Wrap', 'TextAlignment': 'Center'}, caption_setters)
        sizes = {setter.attrib.get('Property'): setter.attrib.get('Value') for setter in close.findall(P + 'Setter')}
        self.assertEqual({'Width': '{StaticResource klcCloseWidth}', 'Height': '{StaticResource klcCloseHeight}',
                          'FontSize': '{StaticResource klcCloseFontSize}', 'Content': '{DynamicResource CloseLabel}'},
                         {key: sizes.get(key) for key in ('Width', 'Height', 'FontSize', 'Content')})
        self.assertNotIn('ContentTemplate', sizes)

    def test_checkbox_has_an_indeterminate_state(self):
        box = _style(_root('KLCodeFoundation.xaml'), 'klcFdnCheckBox')
        values = [t.attrib.get('Value') for t in box.iter(P + 'Trigger') if t.attrib.get('Property') == 'IsChecked']
        self.assertEqual(['True', '{x:Null}'], values)
        names = {p.attrib.get(X + 'Name') for p in box.iter(P + 'Path')}
        self.assertEqual({'CheckMark', 'IndeterminateMark'}, names)

    def test_link_focus_changes_colour_only(self):
        link = _style(_root('KLCodeFoundation.xaml'), 'klcFdnLink')
        for trigger in link.iter(P + 'Trigger'):
            for setter in trigger.iter(P + 'Setter'):
                self.assertNotEqual('FontWeight', setter.attrib.get('Property'), 'focus must not reflow the footer')

    def test_shell_declares_the_body_before_the_chrome_so_keyboard_order_starts_in_the_body(self):
        shell = _style(_root('KLCodeComponents.xaml'), 'klcWindowShell')
        bands = ('klcShell_Body', 'klcShell_Header', 'klcShell_Footer')
        order = [e.attrib.get(X + 'Name') for e in shell.iter() if e.attrib.get(X + 'Name') in bands]
        self.assertEqual(list(bands), order)
        version = next(e for e in shell.iter() if e.attrib.get(X + 'Name') == 'klcFooter_version')
        self.assertEqual('Tool version', version.attrib.get(P + 'AutomationProperties.Name')
                         or version.attrib.get('AutomationProperties.Name'))

    def test_shell_names_every_part_the_python_and_csharp_chrome_binders_look_up(self):
        # GUI/window_chrome.py and src/KLCode.Wpf/WindowChrome.cs bind these by name through the template.
        shell = _style(_root('KLCodeComponents.xaml'), 'klcWindowShell')
        names = {e.attrib.get(X + 'Name') for e in shell.iter() if X + 'Name' in e.attrib}
        self.assertEqual({'klcShell_Body', 'klcShell_Header', 'klcShell_Footer',
                          'klcHeader_logo', 'klcHeader_title', 'klcHeader_close',
                          'klcFooter_version', 'klcFooter_prototype', 'klcFooter_outreach'}, names)
        close = next(e for e in shell.iter(P + 'Button') if e.attrib.get(X + 'Name') == 'klcHeader_close')
        self.assertEqual('{StaticResource klcButtonClose}', close.attrib.get('Style'))
        # The caption comes from the button style.
        self.assertIsNone(close.attrib.get('Content'))

    def test_disabled_states_use_the_disabled_brushes_without_stacking_opacity(self):
        for name in ('KLCodeFoundation.xaml', 'KLCodeComponents.xaml'):
            self.assertNotRegex(_read(name), r'Property="Opacity"\s+Value="0\.6"', name)
        slider = _style(_root('KLCodeFoundation.xaml'), 'klcFdnSlider')
        disabled = next(trigger for trigger in slider.iter(P + 'Trigger')
                        if trigger.get('Property') == 'IsEnabled' and trigger.get('Value') == 'False')
        opacity = [setter for setter in disabled.findall(P + 'Setter') if setter.get('Property') == 'Opacity']
        self.assertEqual([None], [setter.get('TargetName') for setter in opacity])


if __name__ == '__main__':
    unittest.main()
