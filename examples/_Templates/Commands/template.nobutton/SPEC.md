# No-button Template contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/Commands/template.nobutton` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `examples/_Templates/Commands/template.nobutton`, `bundles/_Templates/Commands/template.nobutton`, `bundles/_Templates/Commands/Name.nobutton`, `bundles/_Templates/Name.nobutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Maturity | Copyable training template |
| Tool version | `v0.0` |
| Status/origin | Unreleased original training starter |
| pyRevit profile | Installed pyRevit 7.0.0.26278 |
| Eligible parent | Panel directly for this starter. |
| Revit versions live-tested | Pending |

## Behavior and scope

pyRevit discovers the command for Search without creating a ribbon item. Its action only writes a message to pyRevit output.

## Bundle contract

| Component | Contract |
| --- | --- |
| [script.py](script.py) | Prints the starter message when the user runs the Search result. |
| [bundle.yaml](bundle.yaml) | The YAML title and tooltip version match the script metadata. |
| Placement and assets | Omit this command from the panel’s visible `layout`. The bundle needs no ribbon artwork. |

See the [README](README.md) for the bundle overview.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#no-button-bundle)

## Validation

### Automated checks

- Validate the metadata with `scripts.check_tool_metadata.validate_bundle`.
- Compile `script.py` with the target IronPython engine.
- Exercise the command path with host stubs.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Load the bundle in a panel | The command is findable in pyRevit Search. |
| Run it from Search | The output window shows `Name no-button starter ran.` |

Record the Revit and pyRevit versions with live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial no-button starter. | `c065a42` added the starter. [Task 26](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-26) records its development checks. |

Use the copied command’s identity and Git-backed history in its SPEC.
[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)
