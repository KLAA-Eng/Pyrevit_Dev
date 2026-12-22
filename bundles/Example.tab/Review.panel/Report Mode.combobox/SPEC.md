# Report Mode contract

| Field | Value |
| --- | --- |
| Bundle path | `bundles/Example.tab/Review.panel/Report Mode.combobox` |
| Tool ID | `training-report-mode` |
| Path aliases | `bundles/Example.tab/Review.panel/Report Mode.combobox` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original Drawing Review Lab example |
| pyRevit profile | Installed pyRevit 7.0.0.26278 |

## Loader and runtime

`bundle.yaml` supplies ordered `brief` and `detailed` member IDs. Revit initially selects the first added member. The optional `__cmb_on_change__(sender, args, ctx)` callback receives `CurrentChanged` and stores `sender.Current.Name` in `ctx.user_data` when the control has a current member.

`bundle.yaml` supplies the command metadata, `script.py` defines the runtime,
and the three Markdown documents give human, agent, and technical guidance.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#combobox-bundle) · [Autodesk ComboBox.Current reference](https://help.autodesk.com/view/RVT/2026/ENU/?guid=114dac7f-7920-964e-4b54-808eb6d96d56)

## Effects and verification

The selected member ID stays in the control's session context. The selection
is independent of the model, the local preferences file, and Sheet Summary.
Check both member IDs and their order, the three handler arguments, and the no-current-item behavior. Live ribbon verification is pending.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial training example. | [Task 31](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-31) development changes. |
