from pyrevit import DB, revit


def count_viewports(doc):
    return DB.FilteredElementCollector(doc).OfClass(DB.Viewport).GetElementCount()


doc = revit.doc
if doc is None or doc.IsFamilyDocument:
    print("Open a project to count viewports.")
else:
    print("Viewports: {0}".format(count_viewports(doc)))
