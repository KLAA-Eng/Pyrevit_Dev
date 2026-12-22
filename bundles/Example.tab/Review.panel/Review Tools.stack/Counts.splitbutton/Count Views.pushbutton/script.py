# -*- coding: utf-8 -*-
__title__ = "Count Views"
__version__ = "v0.0"

from pyrevit import DB, revit


def main():
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        print("Open a Revit project to count its views.")
        return

    excluded_types = (
        DB.ViewType.Internal,
        DB.ViewType.ProjectBrowser,
        DB.ViewType.SystemBrowser,
        DB.ViewType.Undefined,
    )
    view_count = 0
    for view in DB.FilteredElementCollector(doc).OfClass(DB.View):
        if view.IsTemplate or isinstance(view, DB.ViewSheet):
            continue
        if view.ViewType in excluded_types:
            continue
        view_count += 1

    print("Project views: {0}".format(view_count))

main()
