# Review Flag contract

| Field | Value |
| --- | --- |
| Bundle path | `bundles/Example.tab/Review.panel/Review Flag.smartbutton` |
| Tool ID | `training-review-flag` |
| Path aliases | `bundles/Example.tab/Review.panel/Review Flag.smartbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original Drawing Review Lab example |
| pyRevit profile | Installed pyRevit 7.0.0.26278 |

## Loader and runtime

pyRevit calls `__selfinit__(script_cmp, ui_button_cmp, __rvt__)` during ribbon initialization. It reads the `enabled` flag from the `DrawingReviewLab.ReviewFlag` configuration section, sets the button title via the supplied wrapper, and returns `True`. The guarded `__main__` path inverts the flag, saves the section, then refreshes the label on the current button if available.

`bundle.yaml` supplies the command metadata, `script.py` defines the runtime,
and the three Markdown documents give human, agent, and technical guidance.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#smart-button-command-bundle)

## Effects and verification

Startup does not save, and neither path needs an open document. Toggling changes a local preference and ribbon label only.
Test startup and clicks with the flag off and on. Confirm the default when no setting exists. Live ribbon verification is pending.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial training example. | [Task 30](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-30) development changes. |
