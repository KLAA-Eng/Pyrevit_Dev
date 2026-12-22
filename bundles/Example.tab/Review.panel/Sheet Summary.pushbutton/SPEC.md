# Sheet Summary contract

| Field | Value |
| --- | --- |
| Bundle path | `bundles/Example.tab/Review.panel/Sheet Summary.pushbutton` |
| Tool ID | `training-sheet-summary` |
| Path aliases | `bundles/Example.tab/Review.panel/Sheet Summary.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original Drawing Review Lab example, based on the repository's generic pushbutton starter |

## Loader and runtime

The panel `layout` lists the exact folder stem `Sheet Summary`. The loader
uses `bundle.yaml` for the title, author, tooltip, and `context: zero-doc`, and
normal click executes `script.py`. The starter profile is installed pyRevit
7.0.0.26278. `README.md` describes the human workflow, `AGENTS.md` describes
editing and verification, and this file owns the technical behavior.
[pyRevit context reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/context/)

The command reads `pyrevit.revit.doc` once and checks for a project document.
It collects `Autodesk.Revit.DB.ViewSheet` elements in that document. It counts
`IsPlaceholder` separately and sorts the other sheets by `SheetNumber` then
`Name` using lexical order. The collector and properties are provided by the
Revit API via `pyrevit.DB`. [ViewSheet API reference](https://help.autodesk.com/cloudhelp/2026/ENU/Revit-API-MainReference/files/html/af2ee879-173d-df3a-9793-8d5750a17b49.htm)

## Output and boundaries

Without a project document, the command prints a short instruction and returns
before constructing a collector. With a project it prints both counts, followed
by the model sheet list or an empty-list message. The action reads model data and
prints output, with no transaction or confirmation dialog. Cancellation and
rollback are inapplicable to the read-only operation. Unexpected Revit API
errors follow the pyRevit command runner's error reporting.

Live ribbon verification awaits a future disposable host.
[Task 7](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-7)

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial read-only sheet report example. | Task 7 development changes. |
