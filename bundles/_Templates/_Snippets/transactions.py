from pyrevit import DB, revit


def main():
    uidoc = revit.uidoc
    if uidoc is None or uidoc.Document.IsFamilyDocument or uidoc.Document.IsReadOnly:
        print("Open a writable disposable project.")
        return
    selected = list(uidoc.Selection.GetElementIds())
    if len(selected) != 1:
        print("Select one element with a writable Mark.")
        return

    doc = uidoc.Document
    element = doc.GetElement(selected[0])
    mark = element.get_Parameter(DB.BuiltInParameter.ALL_MODEL_MARK) if element else None
    if mark is None or mark.IsReadOnly or mark.StorageType != DB.StorageType.String:
        print("The selected element has no writable text Mark.")
        return

    with DB.Transaction(doc, "Preview a training mark") as transaction:
        if transaction.Start() != DB.TransactionStatus.Started:
            print("The preview transaction did not start.")
            return
        try:
            if not mark.Set("LAB-PREVIEW"):
                raise ValueError("Revit did not accept the training mark.")
            print("Preview value: {0}".format(mark.AsString()))
        finally:
            if transaction.RollBack() != DB.TransactionStatus.RolledBack:
                raise RuntimeError("Revit did not confirm the preview rollback.")

    print("Preview rolled back. Current Mark: {0}".format(mark.AsString() or "(empty)"))


main()
