# -*- coding: utf-8 -*-
__title__ = "Sheet Report"
__version__ = "v0.0"


# ╦╔╦╗╔═╗╔═╗╦═╗╔╦╗╔═╗
# ║║║║╠═╝║ ║╠╦╝ ║ ╚═╗
# ╩╩ ╩╩  ╚═╝╩╚═ ╩ ╚═╝
# ==================================================================
# Imports
# ------------------------------------------------------------------

from pyrevit import DB, revit


# ╔╦╗╔═╗╦╔╗╔
# ║║║╠═╣║║║║
# ╩ ╩╩ ╩╩╝╚╝
# ==================================================================
# Main
# ------------------------------------------------------------------

def main():
    """List non-placeholder sheets in the active project."""
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        print("Open a Revit project to run the sheet report.")
        return

    sheets = DB.FilteredElementCollector(doc).OfClass(DB.ViewSheet)
    rows = sorted((sheet.SheetNumber, sheet.Name)
                  for sheet in sheets if not sheet.IsPlaceholder)
    if not rows:
        print("The active project has no non-placeholder sheets.")
        return

    for number, name in rows:
        print(u"{0} - {1}".format(number, name))


if __name__ == "__main__":
    main()
