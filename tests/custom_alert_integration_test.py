from __future__ import print_function

import os
import unittest

from repo_paths import TAB_NAME


PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEEL_PSF_SCRIPT = os.path.join(
    PROJECT_ROOT,
    TAB_NAME,
    '05 DevSandbox.panel',
    'Prototype.pulldown',
    'Steel PSF.pushbutton',
    'script.py')


class SteelPSFDefaultMessageTests(unittest.TestCase):
    def test_steel_psf_uses_shared_dialog_adapter_for_messages(self):
        with open(STEEL_PSF_SCRIPT, 'r') as script_file:
            source = script_file.read()

        self.assertNotIn('from GUI.SteelPSFReport import show_steel_psf_report', source)
        self.assertIn('tool_dialogs.alert(', source)
        self.assertNotIn('forms.alert(', source)
        self.assertIn('script.get_output()', source)


if __name__ == '__main__':
    unittest.main()
