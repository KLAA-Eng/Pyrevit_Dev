# Run Bundled Command contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab/example.panel/Add-in Commands.splitpushbutton/Run Bundled Command.invokebutton` |
| Tool ID | `example-run-bundled-command` |
| Path aliases | `examples/Example.tab/example.panel/Add-in Commands.splitpushbutton/Run Bundled Command.invokebutton`, `bundles/Example.tab/example.panel/Add-in Commands.splitpushbutton/Run Bundled Command.invokebutton` |
| Version inputs | `bundle.yaml`, `bin/Revit2024/TrainingCommands.dll`, `source/TrainingCommands.csproj`, `source/TrainingReport.cs` |
| Tool version | `v0.0` |
| Status/origin | Unreleased training example derived from the [invoke button starter](../../../../_Templates/Commands/template.invokebutton/README.md). |
| Maintainer | Example Tools |
| Revit versions live-tested | Pending |

## Behavior and scope

The main area of the split-push button invokes `Example.TrainingReport`.
The external command opens an **Invoke Button Example** confirmation dialog
and returns `Result.Succeeded`. The sample uses `TransactionMode.ReadOnly`.

## Bundle contract

| Component | Contract |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Gates the button to Revit 2024 and identifies the DLL by explicit bundle-relative path. |
| [bin/Revit2024/TrainingCommands.dll](bin/Revit2024/TrainingCommands.dll) | Supplies `TrainingCommands` and its `Example.TrainingReport` command. |
| [source/](source/) | Builds the command for x64 .NET Framework 4.8 against the Revit 2024 API and UI assemblies. |

The pyRevit 7.0 command generator resolves the DLL path while building the
wrapper. Its invoke engine loads the DLL from bytes when the wrapper runs.
See the [link contract](../Run%20Loaded%20Command.linkbutton/SPEC.md) for
the resulting load sequence and why the sample sits one level below `bin/`.

[pyRevit 7.0 wrapper resolver](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitAssemblyBuilder/AssemblyMaker/CommandTypeGenerator.cs#L359-L392) · [pyRevit 7.0 invoke engine](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLabs.PyRevit.Runtime/InvokableDLLEngine.cs#L19-L46)

## Validation

### Automated checks

- Validate the metadata with `scripts.check_tool_metadata.validate_bundle`.
- Check that the relative DLL path resolves and that the assembly name, command
  class, target framework, and version bounds match the payload and build project.
- Run `python -m unittest discover -s tests -p bundle_training_test.py`.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Click Run Bundled Command in Revit 2024. | The confirmation dialog opens and the project is unchanged. |
| Load the example in another Revit version. | pyRevit filters the command from the ribbon. |

Record the Revit and pyRevit versions with live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added the primary action using the supplied Revit 2024 DLL. | Pending Git record for this example. `2a3fee2` records the source payload. |

[Repository tool versioning](../../../../../docs.ai/TOOL_VERSIONING.md)
