# Invoke Training Report contract

| Field | Value |
| --- | --- |
| Tool ID | `drawing-review-lab-invoke-training-report` |
| Path aliases | `bundles/Example.tab/Integrations.panel/Invoke Training Report.invokebutton` |
| Version inputs | `bundle.yaml`, companion C# source and build definition |
| Status/origin | Original Drawing Review Lab example, unreleased. |
| Tool version | `v0.0` |

## Loader and payload

The direct `.invokebutton` child uses `assembly` and `command_class` to launch the companion `IExternalCommand`. Its resolved local path is `lib/TrainingCommands.dll` and its class is `DrawingReviewLab.ReportTrainingContext`. Revit 2026.5 and .NET 10 are the fixture target. The YAML minimum year cannot express a 2026 patch level. No command script is required.

[bundle.yaml](bundle.yaml) contains metadata, [README.md](README.md) contains use and prerequisites, and [AGENTS.md](AGENTS.md) contains maintenance guidance. [pyRevit invoke contract](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#invoke-button-bundle)

## Effects and verification

The C# command reads the active document and view and opens a report dialog. It has no model writes. The dialog can display a no-document message if the host calls the command in that state. A missing or incompatible DLL blocks execution.

Verify both YAML bindings against the project and C# source, and repeat the documented build before staging the DLL. Host invocation remains pending.

## Main-delivery history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial fictional training command. | `20cf3e6` is the recorded training baseline. |
