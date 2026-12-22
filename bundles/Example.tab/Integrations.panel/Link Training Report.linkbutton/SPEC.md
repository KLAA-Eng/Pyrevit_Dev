# Link Training Report contract

| Field | Value |
| --- | --- |
| Tool ID | `drawing-review-lab-link-training-report` |
| Path aliases | `bundles/Example.tab/Integrations.panel/Link Training Report.linkbutton` |
| Version inputs | `bundle.yaml`, companion C# source and build definition |
| Status/origin | Original Drawing Review Lab example, unreleased. |
| Tool version | `v0.0` |

## Loader and payload

The direct `.linkbutton` child names `TrainingCommands.dll` and `DrawingReviewLab.ReportTrainingContext` in `bundle.yaml`. They identify the companion already loaded by Revit at ribbon creation. The link bundle has no script and ships no DLL. The minimum Revit year in YAML cannot express the required .NET 10 host patch, Revit 2026.5.

[bundle.yaml](bundle.yaml) contains metadata, [README.md](README.md) contains use and prerequisites, and [AGENTS.md](AGENTS.md) contains maintenance guidance. [pyRevit link contract](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#link-button-bundle)

## Effects and verification

The target C# command reads document and view names and shows a dialog. It has no model writes. A missing loaded assembly or command class leaves the link unavailable.

Check the assembly and class against the companion source and compare the link requirements with the invoke bundle. Live verification requires the loaded add-in in a disposable host.

## Main-delivery history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial fictional training command. | `20cf3e6` is the recorded training baseline. |
