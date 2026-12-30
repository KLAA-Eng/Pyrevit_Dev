# Smartbutton Template contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/Commands/template.smartbutton` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `examples/_Templates/Commands/template.smartbutton`, `bundles/_Templates/Commands/template.smartbutton`, `bundles/_Templates/Commands/Name.smartbutton`, `bundles/_Templates/Name.smartbutton` |
| Version inputs | `bundle.yaml`, `script.py`, `on.png`, `off.png` |
| Maturity | Copyable training template |
| Tool version | `v0.0` |
| Status/origin | Unreleased original training starter |
| pyRevit profile | Installed pyRevit 7.0.0.26278 |
| Eligible parent | Panel, compatible stack, or command group. |
| Revit versions live-tested | Pending |

## Behavior and scope

`__selfinit__(script_cmp, ui_button_cmp, __rvt__)` updates the button title and returns `True`. The startup path can run without a document. The `__main__` guard reserves the output message for a normal click.

## Bundle contract

| Component | Contract |
| --- | --- |
| [script.py](script.py) | Sets the title at ribbon build time and prints the click message. |
| [bundle.yaml](bundle.yaml) | The YAML title and tooltip version match the script metadata. |
| State artwork | The included green `on.png` and orange `off.png` are available to `script.toggle_icon(state)` in a stateful copy. |

See the [README](README.md) for the bundle overview.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#smart-button-command-bundle)

## Validation

### Automated checks

- Validate the metadata with `scripts.check_tool_metadata.validate_bundle`.
- Compile `script.py` with the target IronPython engine.
- Exercise the command path with host stubs.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Build or reload the ribbon without a model | The starter initializes with the title `Name`. |
| Click the initialized button | The output window shows `Name smartbutton ran.` |

Record the Revit and pyRevit versions with live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Included KLCode cone artwork for the on and off states. | `c065a42` added the starter. [Task 23](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-23) records its development checks. |

Use the copied command’s identity and Git-backed history in its SPEC.
[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)
