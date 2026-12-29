# -*- coding: utf-8 -*-
__title__ = "Model Summary"
__version__ = "v0.0"


# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
# ==================================================================
# Imports
# ------------------------------------------------------------------

from pyrevit import DB, revit, script


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Main
# ------------------------------------------------------------------

def main():
    """Print a summary of the active project."""
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        print("Open a Revit project to view the model summary.")
        return

    levels = DB.FilteredElementCollector(doc).OfClass(DB.Level)
    print(u"Project: {0}".format(doc.Title))
    print("Levels: {0}".format(levels.GetElementCount()))

    settings = script.get_config("BundleTraining.Example.PanelSettings")
    if settings.get_option("show_active_view", True):
        active_view = doc.ActiveView
        if active_view is not None:
            print(u"Active view: {0}".format(active_view.Name))


if __name__ == "__main__":
    main()
