from pyrevit import DB, revit


def main():
    uidoc = revit.uidoc
    if uidoc is None:
        print("Open a document and select one element.")
        return
    selected = list(uidoc.Selection.GetElementIds())
    if len(selected) != 1:
        print("Select one element to inspect its Mark.")
        return

    element = uidoc.Document.GetElement(selected[0])
    mark = element.get_Parameter(DB.BuiltInParameter.ALL_MODEL_MARK) if element else None
    if mark is None or mark.StorageType != DB.StorageType.String:
        print("The selected element has no text Mark.")
        return
    print("Mark: {0}".format(mark.AsString() or "(empty)"))


main()
