from pyrevit import DB, revit


def main():
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument:
        print("Open a project to review sheet view placements.")
        return

    sheets = DB.FilteredElementCollector(doc).OfClass(DB.ViewSheet)
    placed_sheets = sorted(
        (sheet for sheet in sheets if not sheet.IsPlaceholder),
        key=lambda sheet: sheet.SheetNumber,
    )
    if not placed_sheets:
        print("The project has no sheets with a drawing surface.")
    for sheet in placed_sheets:
        print("{0}: {1} placed views".format(sheet.SheetNumber, sheet.GetAllPlacedViews().Count))


main()
