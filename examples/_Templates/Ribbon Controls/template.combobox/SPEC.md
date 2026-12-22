# Combo box starter contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/Ribbon Controls/template.combobox` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `examples/_Templates/Ribbon Controls/template.combobox`, `bundles/_Templates/Ribbon Controls/template.combobox`, `bundles/_Templates/Ribbon Controls/Name.combobox`, `bundles/_Templates/Commands/Name.combobox`, `bundles/_Templates/Name.combobox` |
| Version inputs | `bundle.yaml`, `script.py` |
| Maturity | Copyable training template |
| Tool version | `v0.0` |
| Status/origin | Unreleased original training starter |
| Maintainer | KL&A |
| pyRevit profile | Installed C# loader 7.0.0.26278 |
| Revit versions live-tested | Pending |

## Behavior and scope

A named copy belongs directly under a panel in the 7.0 C# ribbon builder.
Revit initially selects the first valid member added to a new control. The
starter declares **Standard** first. Its change handler stores the current
member’s `Name` under `ctx.user_data["selected_id"]`. An event with no
current item leaves this dictionary intact. The starter’s effects are confined
to the ribbon control and its callback context. The 7.0 builder can reuse the ribbon
control on reload, so treat default selection as a creation-time behavior.

## Bundle contract

| Component | Contract |
| --- | --- |
| [bundle.yaml](bundle.yaml) | The title and tooltip match the script metadata and tool version. The starter declares two ordered members. |
| [script.py](script.py) | Optional for a static dropdown. The 7.0 executor reads the script during ribbon setup and wires recognized callback functions in IronPython. |
| Control icons | Optional `icon.png` and `icon.dark.png` apply to the control. A member icon uses its own relative file path. |

### Member metadata

The installed 7.0 C# parser accepts a scalar list item, an `[id, text]`
pair, a rich map in the list, or a top-level ID-to-text mapping. A scalar
uses the same value for ID and text. A rich map with one of `id` and `text`
uses that value for the missing field. Use nonempty, unique IDs.

| Rich list key | 7.0 C# behavior |
| --- | --- |
| `id` | Stable member ID exposed through `sender.Current.Name`. |
| `text` | Displayed option label. |
| `group` | Optional group heading. |
| `icon` | Optional icon path relative to the bundle folder. Use a 16 × 16 PNG for member artwork. |
| `tooltip` | Optional member tooltip. |

Use the canonical member keys above with the installed 7.0 C# loader.
The upstream guide also lists member aliases `name`, `title`, and
`groupName`, member extensions `longDescription`/`tooltip_ext` and
`tooltipImage`/`tooltip_image`, and the control-level `tooltip_ext`
and `help_url` options. The installed parser recognizes `tooltip_image`.
The inspected 7.0 builder applies group, tooltip, and icon to each member
and sets the control tooltip from `tooltip`. Verify the other documented
options on the target loader before using them.
[pyRevit combo box metadata](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#configuration-bundleyaml)

### Script entry points

| Function | Revit event |
| --- | --- |
| `__cmb_on_change__(sender, args, ctx)` | `CurrentChanged` |
| `__cmb_dropdown_open__(sender, args, ctx)` | `DropDownOpened` |
| `__cmb_dropdown_close__(sender, args, ctx)` | `DropDownClosed` |

Ribbon setup executes top-level definitions and registers these handlers.
The 7.0 C# executor looks for the three named callbacks. Use the open
callback for deferred setup and keep it free of modal dialogs.
`ctx` exposes the current item and control, a per-context `user_data`
dictionary, lookup by member name or text, and `set_current`.
`ctx.ui_item` can add one member or a batch, add a separator, list members,
change selection, and set visibility or enabled state. For dynamic
members, check existing IDs before adding items on open. Use
`ctx.ui_item.add_separator()` for an explicit separator.
[pyRevit callbacks and wrapper API](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#script-integration)

## Validation

### Automated checks

- Run the bundle training and tool metadata tests. Verify unique member IDs
  and the intended first item.
- Compile the script using the target IronPython engine. Exercise a valid
  change and a callback with no current item.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Build a new panel with the starter | Both members appear in declared order and Standard is initially selected. |
| Switch between members | The current member matches the option picked and its ID is recorded in the active callback context. |
| Add a group or an icon in a named copy | Revit renders the heading or indicated artwork. Verify script-added items and separators when the copy uses them. |

Record the Revit and pyRevit versions with live verification.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial combo box starter. | `c065a42` records the original starter. [Task 24](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-24) records its development checks. |

[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)
