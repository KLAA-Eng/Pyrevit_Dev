# Link a command from an already-loaded Revit add-in contract

| Field | Value |
| --- | --- |
| Tool ID | `replace-with-stable-link-id` |
| Path aliases | `bundles/_Templates/Commands/Name.linkbutton`, `bundles/_Templates/Name.linkbutton` |
| Version inputs | `bundle.yaml` |
| Status/origin | Generic training starter, unreleased. |
| Tool version | `v0.0` |

## Loader and payload

`bundle.yaml` points to the loaded add-in with `assembly` and the fully qualified `command_class`. If the command has a custom availability handler, `availability_class` names an `IExternalCommandAvailability` implementation in the same assembly. The bundle has no script, DLL deployment step, or add-in registration entry point.

[README.md](README.md) explains use, [AGENTS.md](AGENTS.md) explains copying, and [bundle.yaml](bundle.yaml) supplies the loader metadata. Eligible parent placement is a panel, stack, or command group.

## Effects and verification

Effects, cancellation, and failure handling belong to the target add-in. The link needs that assembly already loaded at ribbon creation. A missing target prevents it from working even if the DLL exists on disk.

The starter has a static metadata contract. Verify the supplied fixture and execution in the copied bundle's target host. [pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#link-button-bundle)

## Main-delivery history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial training contract. | `20cf3e6` is the recorded training baseline. |
