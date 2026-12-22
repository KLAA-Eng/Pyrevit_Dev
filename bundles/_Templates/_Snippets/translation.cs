using Autodesk.Revit.DB;

public static class ReviewCounts
{
    // Pass a project document from the command's host context.
    public static int CountViewports(Document document)
    {
        using (var collector = new FilteredElementCollector(document))
        {
            return collector.OfClass(typeof(Viewport)).GetElementCount();
        }
    }
}
