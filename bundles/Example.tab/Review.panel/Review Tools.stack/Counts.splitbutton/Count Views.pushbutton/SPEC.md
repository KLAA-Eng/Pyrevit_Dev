# Count Views contract

| Field | Contract |
| --- | --- |
| Tool ID | `training-count-views` |
| Path aliases | `bundles/Example.tab/Review.panel/Review Tools.stack/Counts.splitbutton/Count Views.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original Drawing Review Lab example. |
| Baseline | Installed pyRevit 7.0.0.26278. |

## Loader and behavior

The parent layout lists the exact folder stem `Count Views`.
A normal click runs `script.py`. `bundle.yaml` supplies title, author, versioned tooltip, and `context: zero-doc` so the command can explain missing document context.
[README.md](README.md) covers use. [AGENTS.md](AGENTS.md) covers maintenance.

The script collects `View` objects and excludes `ViewSheet`, templates, and views with `Internal`, `ProjectBrowser`, `SystemBrowser`, or `Undefined` types. The count includes ordinary schedules. No project or a family document produces an instruction before any collector is created.

The action reads the active context and prints to the pyRevit output window. It opens no transaction and has no cancellation or rollback path. Unexpected API errors follow pyRevit's normal error reporting.

[Revit view types](https://help.autodesk.com/cloudhelp/2025/ENU/Revit-API/files/Revit_API_Developers_Guide/Basic_Interaction_with_Revit_Elements/Views/View_Types/Revit_API_Revit_API_Developers_Guide_Basic_Interaction_with_Revit_Elements_Views_View_Types_Overview_html.html) · [Task 17](../../../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-17)

## Verification

Check Python syntax, matching metadata, and the documented output branches. Live ribbon verification awaits a disposable host.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Adds the Count Views example. | Task 17 development changes. |
