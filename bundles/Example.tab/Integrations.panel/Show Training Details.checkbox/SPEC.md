# Show Training Details contract

| Field | Value |
| --- | --- |
| Tool ID | `drawing-review-lab-show-training-details` |
| Path aliases | `bundles/Example.tab/Integrations.panel/Show Training Details.checkbox` |
| Version inputs | `bundle.yaml`, `script.py` |
| Status/origin | Original Drawing Review Lab example, unreleased. |
| Tool version | `v0.0` |

## Loader and payload

The direct `.checkbox` child uses `checked: false` in YAML as its first-load default. `script.py` implements `__chk_init__(ctx)` to restore a saved boolean and `__chk_on_change__(sender, args, ctx)` to save the new state. The change handler is attached after initialization, so restoration does not save config again.

[bundle.yaml](bundle.yaml) contains metadata, [README.md](README.md) contains use and prerequisites, and [AGENTS.md](AGENTS.md) contains maintenance guidance. [pyRevit 7.2+ checkbox contract](https://docs.pyrevitlabs.io/latest/extensions/#bundle-structure)

## Effects and verification

The change callback updates the command's own pyRevit user-config section. The callbacks run outside Revit API context and never inspect or modify a model. There is no dialog or cancel step. If initialization fails, the loader leaves the change handler disconnected until reload.

Check callback signatures and the boolean setting against the 7.2+ contract. The 7.0 profile skips this suffix. Runtime verification awaits a pyRevit 7.2.0+ disposable host.

## Main-delivery history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial fictional training command. | `20cf3e6` is the recorded training baseline. |
