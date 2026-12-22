from pyrevit import DB, forms, revit


def main():
    doc = revit.doc
    if doc is None or doc.IsFamilyDocument or doc.IsReadOnly:
        print("Open a writable disposable project.")
        return
    if not forms.alert("Create a three-foot training model line at the internal origin?",
                       title="Training model line", ok=False, yes=True, no=True):
        return

    plane = DB.Plane.CreateByNormalAndOrigin(DB.XYZ.BasisZ, DB.XYZ.Zero)
    line = DB.Line.CreateBound(DB.XYZ.Zero, DB.XYZ(3.0, 0.0, 0.0))
    with DB.Transaction(doc, "Create training model line") as transaction:
        if transaction.Start() != DB.TransactionStatus.Started:
            print("The creation transaction did not start.")
            return
        try:
            sketch_plane = DB.SketchPlane.Create(doc, plane)
            doc.Create.NewModelCurve(line, sketch_plane)
            status = transaction.Commit()
        finally:
            if transaction.GetStatus() == DB.TransactionStatus.Started:
                transaction.RollBack()

    if status == DB.TransactionStatus.Committed:
        print("Created the training model line. Use Revit Undo to remove it.")
    else:
        print("Revit did not confirm creation: {0}".format(status))


main()
