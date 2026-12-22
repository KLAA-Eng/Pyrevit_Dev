# -*- coding: utf-8 -*-
__title__ = "Report Active View"
__version__ = "v0.0"

from pyrevit import DB, revit


def main():
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        print("Open a Revit project to report its active view.")
        return

    view = doc.ActiveView
    unsupported_types = (
        DB.ViewType.Internal,
        DB.ViewType.ProjectBrowser,
        DB.ViewType.SystemBrowser,
        DB.ViewType.Undefined,
    )
    if view is None or view.IsTemplate or view.ViewType in unsupported_types:
        print("Activate a project view or sheet to report it.")
        return

    print(u"Active view: {0}".format(view.Name))
    print("View type: {0}".format(view.ViewType))

main()
