# Report Active View contract

| Field | Contract |
| --- | --- |
| Tool ID | `training-report-active-view` |
| Path aliases | `bundles/Example.tab/Review.panel/View Reports.splitpushbutton/Report Active View.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original Drawing Review Lab example. |
| Baseline | Installed pyRevit 7.0.0.26278. |

## Loader and behavior

The parent layout lists the exact folder stem `Report Active View`.
A normal click runs `script.py`. `bundle.yaml` supplies title, author, versioned tooltip, and `context: zero-doc` so the command can explain missing document context.
[README.md](README.md) covers use. [AGENTS.md](AGENTS.md) covers maintenance.

The script reads `Document.ActiveView` from the active project. With a family, missing project, absent view, template, or internal/browser/undefined view, it prints a short instruction and returns. Sheets are valid active views for this report.

The action reads the active context and prints to the pyRevit output window. It opens no transaction and has no cancellation or rollback path. Unexpected API errors follow pyRevit's normal error reporting.

[Revit Document.ActiveView API](https://help.autodesk.com/cloudhelp/2026/ENU/Revit-API-MainReference/files/html/043960ac-dde4-0f45-249f-8161646a4362.htm) · [Task 20](../../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-20)

## Verification

Check Python syntax, matching metadata, and the documented output branches. Live ribbon verification awaits a disposable host.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Adds the Report Active View example. | Task 20 development changes. |
