# -*- coding: utf-8 -*-
"""Exercise the view command with Revit and WPF stand-ins."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
COMMAND = (ROOT / "KL&A Tools_dev.tab" / "03 Core Tools.panel" / "Rename.pulldown"
           / "FindReplace - Views.pushbutton" / "script.py")


class RenameWindow:
    def button_run(self, sender, event):
        self.rename_elements()


class LockedView:
    @property
    def Name(self):
        return "Locked - Dependent 4"

    @Name.setter
    def Name(self, value):
        raise ValueError("View name is locked")


class RenameViewsCommandTests(unittest.TestCase):
    def setUp(self):
        transaction = Mock()
        self.transaction = transaction.return_value
        uidoc = SimpleNamespace(Document=object())
        revit = SimpleNamespace(ActiveUIDocument=uidoc)
        modules = {
            "Autodesk.Revit.DB": SimpleNamespace(Transaction=transaction),
            "pyrevit": SimpleNamespace(forms=Mock()),
            "wpf": Mock(),
            "Renaming.BaseClass_FindReplace": SimpleNamespace(BaseRenaming=RenameWindow),
            "Snippets._selection": SimpleNamespace(get_selected_views=Mock()),
        }
        with patch.dict(sys.modules, modules):
            managers = runpy.run_path(str(ROOT / "lib" / "Snippets" / "_context_manager.py"))
            sys.modules["Snippets._context_manager"] = SimpleNamespace(**managers)
            script = runpy.run_path(str(COMMAND), init_globals={"__revit__": revit})
        command = script["RenameViews"]
        self.window = command.__new__(command)
        self.window.find = "Dependent 4"
        self.window.replace = "AREA C"
        self.window.prefix = ""
        self.window.suffix = ""

    def test_rename_continues_after_a_locked_view_without_reading_element_ids(self):
        dependent = SimpleNamespace(Name="LEVEL 02 - Dependent 4")
        self.window.selected_elements = [LockedView(), dependent]

        with redirect_stdout(StringIO()) as output:
            self.window.button_run(None, None)

        self.assertIn("View name is locked", output.getvalue())
        self.assertEqual("LEVEL 02 - AREA C", dependent.Name)
        self.transaction.Start.assert_called_once()
        self.transaction.Commit.assert_called_once()

    def test_case_buttons_use_current_names_and_ignore_rename_fields(self):
        view = SimpleNamespace(Name="Dépendent 4")
        self.window.selected_elements = [view]
        self.window.prefix = "Prefix - "

        self.window.button_uppercase(None, None)
        self.assertEqual("DÉPENDENT 4", view.Name)
        self.window.button_lowercase(None, None)
        self.assertEqual("dépendent 4", view.Name)
        self.assertEqual(2, self.transaction.Commit.call_count)

    def test_rename_skips_empty_results_and_preserves_blank_find_behavior(self):
        view = SimpleNamespace(Name="AB")
        self.window.selected_elements = [view]
        self.window.find = "AB"
        self.window.replace = ""
        self.window.button_run(None, None)
        self.assertEqual("AB", view.Name)

        self.window.find = ""
        self.window.replace = "-"
        self.window.button_run(None, None)
        self.assertEqual("-A-B-", view.Name)


if __name__ == "__main__":
    unittest.main()
