from pyrevit import DB, revit


def main():
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        print("Open a project to list its levels.")
        return

    levels = DB.FilteredElementCollector(doc).OfClass(DB.Level)
    ordered = sorted(levels, key=lambda level: (level.Elevation, level.Name))
    print("Project levels: {0}".format(len(ordered)))
    for level in ordered:
        print("{0} at {1:.2f} internal ft".format(level.Name, level.Elevation))


main()
