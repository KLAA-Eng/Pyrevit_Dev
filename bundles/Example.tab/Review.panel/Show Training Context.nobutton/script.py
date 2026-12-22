# -*- coding: utf-8 -*-
__title__ = "Show Training Context"
__version__ = "v0.0"

from pyrevit import revit


def main():
    doc = revit.doc
    if doc is None:
        print("Drawing Review Lab context: no document.")
    elif doc.IsFamilyDocument:
        print("Drawing Review Lab context: family document.")
    else:
        print("Drawing Review Lab context: project document.")


main()
