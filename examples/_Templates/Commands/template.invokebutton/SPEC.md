# Invoke button starter contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/Commands/template.invokebutton` |
| Tool ID | `replace-with-stable-invoke-id` |
| Path aliases | `examples/_Templates/Commands/template.invokebutton`, `bundles/_Templates/Commands/template.invokebutton`, `bundles/_Templates/Commands/Name.invokebutton`, `bundles/_Templates/Name.invokebutton` |
| Version inputs | `bundle.yaml`, `bin/TrainingCommands.dll`, `source/TrainingCommands.csproj`, `source/TrainingReport.cs` |
| Tool version | `v0.0` |
| Status/origin | Unreleased. Original generic training starter. |
| Maintainer | KL&A |
| pyRevit reference profile | 7.0.0.26278 baseline |
| Revit versions live-tested | Pending |

## Behavior and scope

pyRevit resolves and invokes the external command on click. The DLL and any
dependencies must be compatible with the host. Model effects and cancellation
behavior come from the supplied command. The example shows a confirmation
dialog and returns success in a read-only Revit command.

## Bundle contract

Use a named copy under an eligible panel, stack, or command group. Set the
tooltip version to the tool version recorded below.

| Component | Contract |
| --- | --- |
| `assembly` | DLL basename in a bundle search path or an explicit assembly path. The recommended staging location is bundle-local `bin/`. |
| `command_class` | Fully qualified `IExternalCommand` name. The starter names it explicitly. |
| Payload | `bin/TrainingCommands.dll` contains `Example.TrainingReport`. The C# source and project are in `source/`. |
| Revit version bounds | The shipped DLL targets .NET Framework 4.8 and the Revit 2024 API. The bundle loads in Revit 2024. |

[pyRevit assembly search paths](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/lib-and-bin/#invoke-button-bundles)

[pyRevit bundle documentation](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#invoke-button-bundle)

## Validation

### Automated checks

- Parse `bundle.yaml` and run `scripts.check_tool_metadata.validate_bundle`
  against the starter from the repository root.
- Check the staged DLL name, build target, and fully qualified command class
  for the copied bundle.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Click in Revit 2024 with the supplied DLL staged. | The Invoke Button Example confirmation dialog opens. |
| Test the copied bundle with the DLL or class missing in a disposable host. | Invocation is unavailable or reports a binding error. |

Record the Revit and pyRevit versions with the live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Included the Revit 2024 sample assembly and its buildable C# source. | `a2d9473` added the starter. `9757158` records its move. |
