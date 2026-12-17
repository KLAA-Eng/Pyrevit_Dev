# -*- coding: utf-8 -*-

__title__ = "Find and Replace in Views"
__version__ = "v1.1"

# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝ IMPORTS
#====================================================================
import os

from pyrevit import forms
import wpf

# Custom
from Renaming.BaseClass_FindReplace import BaseRenaming
from Snippets._context_manager import ef_Transaction, try_except
from Snippets._selection import get_selected_views

# ╔═╗╦  ╔═╗╔═╗╔═╗
# ║  ║  ╠═╣╚═╗╚═╗
# ╚═╝╩═╝╩ ╩╚═╝╚═╝ CLASS
#====================================================================

class RenameViews(BaseRenaming):
    uidoc = __revit__.ActiveUIDocument
    doc   = __revit__.ActiveUIDocument.Document

    def __init__(self):
        self.start(title=__title__, version=__version__)

    def start(self, title, version="Version: _"):
        xaml_file_name = os.path.join(os.path.dirname(__file__), "Script.xaml")

        self.add_wpf_resource()
        wpf.LoadComponent(self, xaml_file_name)
        self.main_title.Text = title
        self.footer_version.Text = version
        self.selected_elements = self.get_selected_elements()

        if self.selected_elements:
            self.ShowDialog()
        else:
            forms.alert("No matching elements for renaming were selected. \nPlease Try again.", exitscript=True, title="Script Cancelled.")

    def get_selected_elements(self):
        return get_selected_views(self.uidoc, title=__title__, version=__version__,
                                  initial_checked_names=[])

    def rename_elements(self):
        find, replace = self.find, self.replace
        prefix, suffix = self.prefix, self.suffix

        def replace_name(name):
            return prefix + name.replace(find, replace) + suffix

        self._rename_views(replace_name)

    def _rename_views(self, transform):
        with ef_Transaction(self.doc, __title__, debug=True):
            for view in self.selected_elements:
                with try_except(debug=True):
                    current_name = view.Name
                    new_name = transform(current_name)
                    if new_name and new_name != current_name:
                        view.Name = new_name

    def button_uppercase(self, sender, e):
        self._rename_views(lambda name: name.upper())

    def button_lowercase(self, sender, e):
        self._rename_views(lambda name: name.lower())

# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝ MAIN
#====================================================================
if __name__ == '__main__':
    x = RenameViews()
