# -*- coding: utf-8 -*-
__title__ = "Count Sheets"
__version__ = "v0.0"

from pyrevit import DB, revit


def main():
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        print("Open a Revit project to count its sheets.")
        return

    model_count = 0
    placeholder_count = 0
    for sheet in DB.FilteredElementCollector(doc).OfClass(DB.ViewSheet):
        if sheet.IsPlaceholder:
            placeholder_count += 1
        else:
            model_count += 1

    print("Model sheets: {0}".format(model_count))
    print("Placeholder sheets: {0}".format(placeholder_count))

main()
