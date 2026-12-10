"""Visual contracts for the floating Command Switch and its pills."""
import os
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = '{http://schemas.microsoft.com/winfx/2006/xaml/presentation}'
X = '{http://schemas.microsoft.com/winfx/2006/xaml}'


def parse(relative):
    return ET.parse(os.path.join(ROOT, relative)).getroot()


class CommandSwitchLookTests(unittest.TestCase):
    def test_panel_uses_the_shared_shadow_without_an_outline(self):
        window = parse('lib/GUI/dialogs/CommandSwitchDialog.xaml')
        self.assertEqual([], [node for node in window.iter() if node.tag.endswith('Effect')])
        panel = next(node for node in window.iter() if node.attrib.get(X + 'Name') == 'switch_panel')
        self.assertEqual('{StaticResource klcBorderFloating}', panel.get('Style'))
        self.assertIsNone(panel.get('BorderThickness'))
        components = parse('lib/GUI/Resources/KLCodeComponents.xaml')
        floating = next(style for style in components.findall(P + 'Style')
                        if style.get(X + 'Key') == 'klcBorderFloating')
        setters = {setter.get('Property'): setter for setter in floating.findall(P + 'Setter')}
        self.assertEqual('0', setters['BorderThickness'].get('Value'))
        self.assertIsNotNone(setters['Effect'].find('.//' + P + 'DropShadowEffect'))

    def test_toggle_pill_has_no_hover_trigger_but_command_pill_keeps_one(self):
        styles = {}
        for name in ('KLCodeFoundation.xaml', 'KLCodeComponents.xaml'):
            styles.update((node.attrib.get(X + 'Key'), node)
                          for node in parse('lib/GUI/Resources/' + name).iter(P + 'Style'))

        def hover(style):
            # Follow BasedOn: the command pill takes its hover from the klcFdnButton template.
            found = []
            while style is not None:
                found += [node for node in style.iter(P + 'Trigger') if node.attrib.get('Property') == 'IsMouseOver']
                base = re.match(r'\{StaticResource (\S+)\}$', style.attrib.get('BasedOn', ''))
                style = styles[base.group(1)] if base else None
            return found
        self.assertEqual([], hover(styles['klcToggleCommand']))
        self.assertEqual(1, len(hover(styles['klcButtonCommand'])))


if __name__ == '__main__':
    unittest.main()
