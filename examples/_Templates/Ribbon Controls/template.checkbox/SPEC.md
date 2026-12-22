# Checkbox Template contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/Ribbon Controls/template.checkbox` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `examples/_Templates/Ribbon Controls/template.checkbox`, `bundles/_Templates/Ribbon Controls/template.checkbox`, `bundles/_Templates/Ribbon Controls/Name.checkbox`, `bundles/_Templates/Commands/Name.checkbox`, `bundles/_Templates/Name.checkbox` |
| Version inputs | `bundle.yaml`, `script.py` |
| Maturity | Copyable training template |
| Tool version | `v0.0` |
| Status/origin | Unreleased original training starter |
| pyRevit profile | pyRevit 7.2.0 or later |
| Revit versions live-tested | Pending |

## Behavior and scope

The starter loads unchecked and displays `Disabled`. Checking it displays
`Enabled`, and unchecking it restores `Disabled`. Both callbacks update the
ribbon label and run outside Revit API context. The checked state resets to
the YAML default on reload. Use Revit command or event infrastructure for
model changes that require a transaction.

## Bundle contract

| Component | Contract |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Provides the ribbon metadata and optional Boolean `checked`. The default is `false`. Match the title and tool version to the script and SPEC. |
| Placement | Place the bundle in a panel or checkbox-only stack. A checkbox stack supports one to three rows. In a mixed stack pyRevit places checkboxes beside the other rows and logs a warning. |
| [script.py](script.py) | Optional IronPython callback module. A metadata-only bundle still displays its checkbox. This starter supplies both callbacks. |
| File options | Use the callbacks for interaction. Checkbox bundles have no alternate Shift-click entry point or ribbon icon variants. |

`__chk_init__(ctx)` runs at ribbon load before pyRevit attaches the change
handler. `__chk_on_change__(sender, args, ctx)` runs when the checked value
changes. Init failure prevents change handler registration. Assigning a new
`ctx.is_checked` value after initialization can trigger another change
callback.

| Callback context | Use |
| --- | --- |
| `is_checked` | Read or set the current checked state. |
| `text`, `enabled`, `visible` | Read or set the label, enabled state, and visibility. |
| `checkbox`, `uiapp` | The underlying ribbon checkbox and Revit application handle. Callbacks using these handles still run outside Revit API context. |
| `directory`, `name`, `display_name` | Bundle location, name without spaces, and display name. |
| `user_data` | Per-checkbox .NET dictionary retained until pyRevit reloads. Under IronPython 2.7, use `ContainsKey` and indexing. |

For persistent preferences, a copied bundle can use `script.get_config()`
and `script.save_config()` with the checkbox’s command scope. Restore any
saved state during initialization before change events are connected.
Callbacks can also be imported from a bundle-local `lib/`.
[pyRevit ribbon bundle reference](https://docs.pyrevitlabs.io/latest/extensions/#bundle-structure) · [Checkbox loader implementation](https://github.com/pyrevitlabs/pyRevit/pull/4133)

## Validation

### Automated checks

- Validate the script and YAML metadata with
  `scripts.check_tool_metadata.validate_bundle`.
- Compile the script in the supported IronPython engines and exercise
  both callbacks with checked and unchecked context stubs.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Load a named copy in a supported panel | The checkbox starts unchecked with the label `Disabled`. |
| Toggle the checkbox on, then off | The label changes to `Enabled`, then `Disabled`. |
| Reload the ribbon with the checkbox checked | The bundle starts unchecked again. |

Record the exact Revit and pyRevit versions with live results. Keep the
checkbox out of a runnable pyRevit 7.0 test set.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial checkbox starter. | `a2d9473` added the starter. [Task 38](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-38) records its development checks. |

Use the copied command’s identity and Git-backed history in its SPEC.
[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)
