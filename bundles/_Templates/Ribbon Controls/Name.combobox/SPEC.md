# Combo box starter contract

| Field | Value |
| --- | --- |
| Bundle path | `bundles/_Templates/Ribbon Controls/Name.combobox` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `bundles/_Templates/Ribbon Controls/Name.combobox`, `bundles/_Templates/Commands/Name.combobox`, `bundles/_Templates/Name.combobox` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original training starter |
| pyRevit profile | Installed pyRevit 7.0.0.26278 |
| Eligible parent | Panel or eligible stack |

## Entry points

The `members` list in `bundle.yaml` adds stable member IDs and display text in order. Revit initially selects the first added member. The optional `__cmb_on_change__(sender, args, ctx)` responds to `CurrentChanged`. It reads `sender.Current.Name` and stores that ID in `ctx.user_data`. The optional open and close handlers use the same argument list.

`bundle.yaml` supplies the command metadata and `script.py` the Python
entry points. `README.md`, `AGENTS.md`, and `SPEC.md` document the starter.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#combobox-bundle) · [Autodesk ComboBox.Current reference](https://help.autodesk.com/view/RVT/2026/ENU/?guid=114dac7f-7920-964e-4b54-808eb6d96d56)

## Effects and verification

The sample changes only the control's session data. It does not persist selections or use a model.
Verify unique IDs, the intended first member, and the handler's three-argument signature. Exercise a change and an event with no current item. Live ribbon verification is pending.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial combo box starter. | [Task 24](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-24) development changes. |
