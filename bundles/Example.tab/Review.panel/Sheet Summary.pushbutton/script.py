# -*- coding: utf-8 -*-
__title__ = "Sheet Summary"
__version__ = "v0.0"

from pyrevit import DB, revit, script


def main():
    doc = revit.doc
    if doc is None:
        print("Open a Revit project to summarize its sheets.")
        return
    if doc.IsFamilyDocument:
        print("Sheet Summary is available in a Revit project document.")
        return

    model_sheets = []
    placeholder_count = 0
    for sheet in DB.FilteredElementCollector(doc).OfClass(DB.ViewSheet):
        if sheet.IsPlaceholder:
            placeholder_count += 1
        else:
            model_sheets.append((sheet.SheetNumber, sheet.Name))

    print("Model sheets: {0}".format(len(model_sheets)))
    print("Placeholder sheets: {0}".format(placeholder_count))
    if not script.get_config().get_option("include_sheet_list", True):
        return
    if not model_sheets:
        print("No model sheets to list.")
        return

    for number, name in sorted(model_sheets):
        print(u"{0} - {1}".format(number, name))


main()
