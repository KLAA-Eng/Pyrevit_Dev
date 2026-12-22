using Autodesk.Revit.Attributes;
using Autodesk.Revit.DB;
using Autodesk.Revit.UI;

namespace Example
{
    [Transaction(TransactionMode.ReadOnly)]
    public sealed class TrainingReport : IExternalCommand
    {
        public Result Execute(ExternalCommandData commandData, ref string message, ElementSet elements)
        {
            TaskDialog.Show("Invoke Button Example", "The bundled TrainingCommands.dll command ran.");
            return Result.Succeeded;
        }
    }
}
