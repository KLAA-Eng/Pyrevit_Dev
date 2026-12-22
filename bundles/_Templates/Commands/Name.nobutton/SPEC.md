# No-button starter contract

| Field | Value |
| --- | --- |
| Bundle path | `bundles/_Templates/Commands/Name.nobutton` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `bundles/_Templates/Commands/Name.nobutton`, `bundles/_Templates/Name.nobutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original training starter |
| pyRevit profile | Installed pyRevit 7.0.0.26278 |
| Eligible parent | Panel directly for this lesson |

## Entry points

`script.py` is compiled as a command and is reachable by pyRevit Search. Keep the named directory under a panel and omit it from the panel's visible `layout`. No icon payload is needed.

`bundle.yaml` supplies the command metadata and `script.py` the Python
entry points. `README.md`, `AGENTS.md`, and `SPEC.md` document the starter.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#no-button-bundle)

## Effects and verification

The command prints a message. It has no model, settings, or file effects.
Check bundle discovery and lack of visible registration. Later exercise pyRevit Search in the disposable host. Live ribbon verification is pending.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial no-button starter. | [Task 26](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-26) development changes. |
