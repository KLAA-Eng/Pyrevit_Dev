# Legacy invoke DLL example contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `bundles/_Templates/Commands/invoke_dll_button-xx` |
| Tool ID | `legacy-invoke-dll-example` |
| Path aliases | `bundles/_Templates/Commands/invoke_dll_button-xx`, `bundles/_Templates/invoke_dll_button-xx` |
| Version inputs | `bundle.yaml`, `bin/AliTpyRevitConcepts.dll` |
| Tool version | `v0.0` |
| Status/origin | Unreleased documentation of a retained compiled-command example. |
| Maintainer | KL&A |
| Revit versions live-tested | Pending |

## Behavior and scope

The folder name is a reference label. A pyRevit ribbon bundle uses the
`.invokebutton` suffix. The supplied DLL declares `AliTpyRevitConcepts.Command`;
its behavior and host compatibility need to be verified before loading it.

## Bundle contract

`assembly` identifies `bin/AliTpyRevitConcepts.dll`. Static assembly metadata
identifies `AliTpyRevitConcepts.Command` as an `IExternalCommand`.

The current folder has a reference suffix. The example `context: zero-doc` is
retained as metadata. Verify that availability fits the invoked command before
registering a copy.

## Validation

Inspect the YAML and the referenced payload before using a copy. Record the
Revit and pyRevit versions and exact scenario for live results.

| Scenario | Expected result |
| --- | --- |
| Static assembly inspection | The DLL contains the specified fully qualified class implementing `IExternalCommand`. |
| Compatible `.invokebutton` copy | pyRevit resolves the DLL and class, and the command behaves as intended in the target Revit host. |

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Documented the legacy assembly and its external command class. | `20cf3e6` records the historical reference move. The current diff records the verified class metadata. |

[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)