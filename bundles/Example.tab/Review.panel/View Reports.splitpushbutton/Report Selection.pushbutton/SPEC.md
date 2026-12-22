# Report Selection contract

| Field | Contract |
| --- | --- |
| Tool ID | `training-report-selection` |
| Path aliases | `bundles/Example.tab/Review.panel/View Reports.splitpushbutton/Report Selection.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original Drawing Review Lab example. |
| Baseline | Installed pyRevit 7.0.0.26278. |

## Loader and behavior

The parent layout lists the exact folder stem `Report Selection`.
A normal click runs `script.py`. `bundle.yaml` supplies title, author, versioned tooltip, and `context: zero-doc` so the command can explain missing document context.
[README.md](README.md) covers use. [AGENTS.md](AGENTS.md) covers maintenance.

The command reads `UIDocument.Selection.GetElementIds().Count` from the active project. It prints an instruction for missing context or a family document. Zero is a valid count. The command neither prompts for a selection nor changes the current selection.

The action reads the active context and prints to the pyRevit output window. It opens no transaction and has no cancellation or rollback path. Unexpected API errors follow pyRevit's normal error reporting.

[Revit selection API](https://help.autodesk.com/cloudhelp/2025/ENU/Revit-API/files/Revit_API_Developers_Guide/Basic_Interaction_with_Revit_Elements/Revit_API_Revit_API_Developers_Guide_Basic_Interaction_with_Revit_Elements_Selection_html.html) · [Task 21](../../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-21)

## Verification

Check Python syntax, matching metadata, and the documented output branches. Live ribbon verification awaits a disposable host.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Adds the Report Selection example. | Task 21 development changes. |
