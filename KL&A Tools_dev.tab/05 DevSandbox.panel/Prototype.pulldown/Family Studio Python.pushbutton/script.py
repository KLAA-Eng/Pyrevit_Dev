# -*- coding: utf-8 -*-
__title__ = "Family Studio (Python)"
__version__ = "v0.1"

# Thin launcher: the window and all logic live in lib/family_studio.
# bundle.yaml keeps the engine persistent so the modeless window and its
# ExternalEvent outlive this script.

from pyrevit import forms  # noqa: F401  (initializes WPF support)

from family_studio.revit_window import FamilyStudioWindow

window = FamilyStudioWindow(__revit__, __title__, __version__)  # noqa: F821
window.open()
