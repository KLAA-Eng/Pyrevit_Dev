# Panel button starter contract

| Field | Value |
| --- | --- |
| Bundle path | `bundles/_Templates/Commands/Name.panelbutton` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `bundles/_Templates/Commands/Name.panelbutton`, `bundles/_Templates/Name.panelbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original training starter |
| pyRevit profile | Installed pyRevit 7.0.0.26278 |
| Eligible parent | Panel directly, one configuration launcher per panel |

## Entry points

A normal click on the panel configuration launcher runs `script.py`. pyRevit uses the standard small panel arrow, independent of custom icons. The bundle is automatically available regardless of document and ignores custom `context` directives.

`bundle.yaml` supplies the command metadata and `script.py` the Python
entry points. `README.md`, `AGENTS.md`, and `SPEC.md` document the starter.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#panel-button-bundle)

## Effects and verification

Only a Yes or No response writes `show_message` in the `BundleTraining.PanelButtonStarter` user config section and calls `script.save_config()`. Cancel returns before opening that section. The preference belongs to this lesson and other tools do not consume it.
Verify a direct panel placement without a second launcher. Run under Yes, No, and Cancel inputs and verify writes and saves only for the two explicit choices. Live ribbon verification is pending.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial panel button starter. | [Task 25](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-25) development changes. |
