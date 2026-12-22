# Count Sheets contract

| Field | Contract |
| --- | --- |
| Tool ID | `training-count-sheets` |
| Path aliases | `bundles/Example.tab/Review.panel/Review Tools.stack/Counts.splitbutton/Count Sheets.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original Drawing Review Lab example. |
| Baseline | Installed pyRevit 7.0.0.26278. |

## Loader and behavior

The parent layout lists the exact folder stem `Count Sheets`.
A normal click runs `script.py`. `bundle.yaml` supplies title, author, versioned tooltip, and `context: zero-doc` so the command can explain missing document context.
[README.md](README.md) covers use. [AGENTS.md](AGENTS.md) covers maintenance.

The script collects `ViewSheet` objects in the active project and classifies them by `IsPlaceholder`. It prints separate counts for model sheets and placeholders. No project or a family document produces an instruction before any collector is created.

The action reads the active context and prints to the pyRevit output window. It opens no transaction and has no cancellation or rollback path. Unexpected API errors follow pyRevit's normal error reporting.

[Revit ViewSheet API](https://help.autodesk.com/cloudhelp/2026/ENU/Revit-API-MainReference/files/html/af2ee879-173d-df3a-9793-8d5750a17b49.htm) · [Task 16](../../../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-16)

## Verification

Check Python syntax, matching metadata, and the documented output branches. Live ribbon verification awaits a disposable host.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Adds the Count Sheets example. | Task 16 development changes. |
