from pyrevit import DB, revit


def main():
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        print("Open a project to list its levels.")
        return

    levels = DB.FilteredElementCollector(doc).OfClass(DB.Level)
    ordered = sorted(levels, key=lambda level: (level.ProjectElevation, level.Name))
    print("Project levels: {0}".format(len(ordered)))
    for level in ordered:
        print("{0} at {1:.2f} ft from the project origin".format(level.Name, level.ProjectElevation))


main()
