using Autodesk.Revit.Attributes;
using Autodesk.Revit.DB;
using Autodesk.Revit.UI;

namespace DrawingReviewLab;

[Transaction(TransactionMode.ReadOnly)]
public sealed class ReportTrainingContext : IExternalCommand
{
    public Result Execute(ExternalCommandData commandData, ref string message, ElementSet elements)
    {
        var uiDocument = commandData.Application.ActiveUIDocument;
        if (uiDocument is null)
        {
            TaskDialog.Show("Training Report", "No active Revit document.");
            return Result.Succeeded;
        }

        var documentName = uiDocument.Document.Title;
        var viewName = uiDocument.ActiveView?.Name ?? "No active view";
        TaskDialog.Show("Training Report", $"Document: {documentName}\nView: {viewName}");
        return Result.Succeeded;
    }
}
