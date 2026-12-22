# Checkbox starter contract

| Field | Value |
| --- | --- |
| Bundle path | `bundles/_Templates/Ribbon Controls/Name.checkbox` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `bundles/_Templates/Ribbon Controls/Name.checkbox`, `bundles/_Templates/Commands/Name.checkbox`, `bundles/_Templates/Name.checkbox` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original training starter |
| pyRevit profile | pyRevit 7.2.0 or later |
| Eligible parent | Panel or stack containing only checkboxes |

## Entry points

`checked: false` provides the unchecked default. `__chk_init__(ctx)` sets the initial label. pyRevit then connects `__chk_on_change__(sender, args, ctx)`, which reads `ctx.is_checked` and updates `ctx.text`. An initialization error prevents change handler registration. These handlers run outside Revit API context.

`bundle.yaml` supplies the command metadata and `script.py` the Python
entry points. `README.md`, `AGENTS.md`, and `SPEC.md` document the starter.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/extensions/#checkbox-bundles)

## Effects and verification

The callbacks update only the checkbox label. They use neither model state nor persistent settings.
In the 7.2.0+ static profile inspect the checked default, both handler signatures, and both label states. Leave the bundle out of a pyRevit 7.0 runnable set. Live ribbon verification is pending.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial checkbox starter. | [Task 38](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-38) development changes. |
