# Review Settings contract

| Field | Value |
| --- | --- |
| Bundle path | `bundles/Example.tab/Review.panel/Review Settings.panelbutton` |
| Tool ID | `training-review-settings` |
| Path aliases | `bundles/Example.tab/Review.panel/Review Settings.panelbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original Drawing Review Lab example |
| pyRevit profile | Installed pyRevit 7.0.0.26278 |

## Loader and runtime

The direct `.panelbutton` child authors the panel's sole configuration launcher. pyRevit supplies the standard arrow and the launcher is available without a document. Normal activation runs `script.py`, which reads `show_hints` in the `DrawingReviewLab.ReviewSettings` section and shows the current value in a Revit task dialog.

`bundle.yaml` supplies the command metadata, `script.py` defines the runtime,
and the three Markdown documents give human, agent, and technical guidance.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#panel-button-bundle)

## Effects and verification

Yes or No sets `show_hints` and saves local configuration. Cancel or closing the dialog returns without saving. This intentionally self-contained preference is displayed when you reopen settings. No other command depends on it.
Test the default, Yes and No saves, and Cancel preserving the saved choice. Live ribbon verification is pending.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial training example. | [Task 32](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-32) development changes. |
