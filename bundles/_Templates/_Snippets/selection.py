from Autodesk.Revit.Exceptions import OperationCanceledException
from Autodesk.Revit.UI.Selection import ObjectType
from pyrevit import revit


def main():
    uidoc = revit.uidoc
    if uidoc is None:
        print("Open a document before picking an element.")
        return

    try:
        reference = uidoc.Selection.PickObject(ObjectType.Element, "Pick an element to inspect.")
    except OperationCanceledException:
        print("Pick cancelled.")
        return

    element = uidoc.Document.GetElement(reference.ElementId)
    if element is None:
        print("The chosen element is no longer available.")
        return
    category = element.Category
    print("Element category: {0}".format(category.Name if category else "Uncategorized"))


main()
