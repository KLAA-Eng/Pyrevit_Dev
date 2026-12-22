# Run Loaded Command contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab/example.panel/Add-in Commands.splitpushbutton/Run Loaded Command.linkbutton` |
| Tool ID | `example-run-loaded-command` |
| Path aliases | `examples/Example.tab/example.panel/Add-in Commands.splitpushbutton/Run Loaded Command.linkbutton`, `bundles/Example.tab/example.panel/Add-in Commands.splitpushbutton/Run Loaded Command.linkbutton` |
| Version inputs | `bundle.yaml` |
| Tool version | `v0.0` |
| Status/origin | Unreleased training example derived from the [link button starter](../../../../_Templates/Commands/template.linkbutton/README.md). |
| Maintainer | Example Tools |
| pyRevit reference profile | Installed pyRevit 7.0.0.26278. |
| Revit versions live-tested | Pending |

## Behavior and scope

On Revit 2024, the menu item binds to `Example.TrainingReport` in the
already-loaded `TrainingCommands` assembly. The shared read-only command
opens the **Invoke Button Example** dialog.

## Bundle contract

[bundle.yaml](bundle.yaml) uses the DLL filename and a fully qualified
command class. When pyRevit builds or reloads this ribbon, its 7.0 link
builder checks known file paths first. Its fallback searches loaded
assemblies by simple name and requires a nonempty `Location` that
resolves to an existing file. The invoke bundle keeps the assembly in
`bin/Revit2024/` and references it by explicit relative path so it
stays outside the bare filename search through `bin/` folders.
Keep other copies of `TrainingCommands.dll` outside those search paths
when testing this layout.

The invoke engine uses `Assembly.Load(File.ReadAllBytes(...))`. This
loads a second command assembly from bytes with an empty `Location`.
The link builder uses the first matching loaded assembly, so use a
fresh Revit session and run the native file-backed command first. Follow
the [README](README.md) to register and run the external command before
reloading pyRevit.

[pyRevit 7.0 link binding and lookup](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitAssemblyBuilder/UIManager/Buttons/LinkButtonBuilder.cs#L190-L287) · [pyRevit 7.0 binary folder search](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitExtensionParser/ParsedExtension.cs#L393-L442) · [pyRevit 7.0 invoke engine](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLabs.PyRevit.Runtime/InvokableDLLEngine.cs#L19-L46) · [Assembly.Location property](https://learn.microsoft.com/en-us/dotnet/api/system.reflection.assembly.location)

## Validation

### Automated checks

- Validate the metadata with `scripts.check_tool_metadata.validate_bundle`.
- Compare the YAML assembly name and fully qualified class with the sibling
  payload, C# project, and README manifest.
- Run `python -m unittest discover -s tests -p bundle_training_test.py`.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Build the ribbon without the sample assembly available to the link lookup. | The link is omitted from the menu. |
| Follow the native command and reload sequence in a fresh Revit 2024 session. | pyRevit adds Run Loaded Command to the menu. Clicking it opens the confirmation dialog. |
| Load the example in another Revit version. | pyRevit filters the command from the ribbon. |

Record the Revit and pyRevit versions with live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added a link to the shared loaded training command. | Pending Git record for this example. |

[Repository tool versioning](../../../../../docs.ai/TOOL_VERSIONING.md)
