# Smartbutton starter contract

| Field | Value |
| --- | --- |
| Bundle path | `bundles/_Templates/Commands/Name.smartbutton` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `bundles/_Templates/Commands/Name.smartbutton`, `bundles/_Templates/Name.smartbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original training starter |
| pyRevit profile | Installed pyRevit 7.0.0.26278 |
| Eligible parent | Panel or eligible stack or command group |

## Entry points

`__selfinit__(script_cmp, ui_button_cmp, __rvt__)` runs as the ribbon is built. It sets the display title using the supplied button wrapper and returns `True`. Returning `False` suppresses the button. The `__main__` guard runs the click action without running it during module initialization.

`bundle.yaml` supplies the command metadata and `script.py` the Python
entry points. `README.md`, `AGENTS.md`, and `SPEC.md` document the starter.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#smart-button-command-bundle)

## Effects and verification

Startup changes the ribbon label only. The click action emits one line without reading a model or writing a preference.
Import under a module name without an active document, call `__selfinit__`, then execute as `__main__` to check the click path. Live ribbon verification is pending.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial smartbutton starter. | [Task 23](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-23) development changes. |
