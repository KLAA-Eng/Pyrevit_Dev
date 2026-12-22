# Invoke a command from a bundle assembly contract

| Field | Value |
| --- | --- |
| Tool ID | `replace-with-stable-invoke-id` |
| Path aliases | `bundles/_Templates/Commands/Name.invokebutton`, `bundles/_Templates/Name.invokebutton` |
| Version inputs | `bundle.yaml` |
| Status/origin | Generic training starter, unreleased. |
| Tool version | `v0.0` |

## Loader and payload

`bundle.yaml` supplies `assembly` and `command_class`. A DLL basename resolves through the bundle or ancestor `lib/` lookup; the loader also documents explicit assembly paths. The fully qualified class binds the intended `IExternalCommand`. This starter uses an explicit class even when the loader can discover a sole command.

[README.md](README.md) explains use, [AGENTS.md](AGENTS.md) explains copying, and [bundle.yaml](bundle.yaml) supplies the loader metadata. Eligible parent placement is a panel, stack, or command group.

## Effects and verification

Effects, cancellation, and failure handling belong to the selected external command. A missing DLL, incompatible host build, or unresolved class prevents invocation.

The starter has a static metadata contract. Verify the supplied fixture and execution in the copied bundle's target host. [pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#invoke-button-bundle)

## Main-delivery history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial training contract. | `20cf3e6` is the recorded training baseline. |
