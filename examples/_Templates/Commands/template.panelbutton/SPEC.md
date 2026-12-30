# Panel button Template contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/Commands/template.panelbutton` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `examples/_Templates/Commands/template.panelbutton`, `bundles/_Templates/Commands/template.panelbutton`, `bundles/_Templates/Commands/Name.panelbutton`, `bundles/_Templates/Name.panelbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Maturity | Copyable training template |
| Tool version | `v0.0` |
| Status/origin | Unreleased original training starter |
| pyRevit profile | Installed pyRevit 7.0.0.26278 |
| Eligible parent | Panel directly, with one configuration launcher. |
| Revit versions live-tested | Pending |

## Behavior and scope

The panel configuration arrow runs `script.py`. Yes or No writes `show_message` under `BundleTraining.PanelButtonStarter` in pyRevit user settings and saves the choice. Canceling returns before opening the configuration section.

## Bundle contract

| Component | Contract |
| --- | --- |
| [script.py](script.py) | Shows the settings dialog and saves an explicit choice. |
| [bundle.yaml](bundle.yaml) | The YAML title and tooltip version match the script metadata. |
| Placement and assets | pyRevit supplies the standard arrow and sets availability automatically. The panel button ignores custom `context` directives. |

See the [README](README.md) for the bundle overview.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#panel-button-bundle)

## Validation

### Automated checks

- Validate the metadata with `scripts.check_tool_metadata.validate_bundle`.
- Compile `script.py` with the target IronPython engine.
- Exercise the command path with host stubs.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Load one launcher directly under a panel | The panel shows its configuration arrow. |
| Choose Yes or No | The `show_message` setting is saved. |
| Cancel or close the dialog | The saved value stays intact. |

Record the Revit and pyRevit versions with live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial panel button starter. | `c065a42` added the starter. [Task 25](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-25) records its development checks. |

Use the copied command’s identity and Git-backed history in its SPEC.
[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)
