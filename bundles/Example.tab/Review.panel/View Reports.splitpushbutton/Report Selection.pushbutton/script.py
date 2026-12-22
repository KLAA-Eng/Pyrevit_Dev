# -*- coding: utf-8 -*-
__title__ = "Report Selection"
__version__ = "v0.0"

from pyrevit import revit


def main():
    uidoc = revit.uidoc
    if uidoc is None or uidoc.Document.IsFamilyDocument:
        print("Open a Revit project to report its selection.")
        return

    selected_count = uidoc.Selection.GetElementIds().Count
    print("Selected elements: {0}".format(selected_count))

main()
