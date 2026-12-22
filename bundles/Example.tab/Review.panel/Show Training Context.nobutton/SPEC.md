# Show Training Context contract

| Field | Value |
| --- | --- |
| Bundle path | `bundles/Example.tab/Review.panel/Show Training Context.nobutton` |
| Tool ID | `training-show-training-context` |
| Path aliases | `bundles/Example.tab/Review.panel/Show Training Context.nobutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original Drawing Review Lab example |
| pyRevit profile | Installed pyRevit 7.0.0.26278 |

## Loader and runtime

pyRevit discovers the direct panel child as a `.nobutton` command for pyRevit Search. It has no explicit panel layout entry or ribbon control. Running the Search result executes `script.py`, which reads `revit.doc` once and reports its document context. `context: zero-doc` allows execution without an open document.

`bundle.yaml` supplies the command metadata, `script.py` defines the runtime,
and the three Markdown documents give human, agent, and technical guidance.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#no-button-bundle)

## Effects and verification

The command reads only the context type and prints a line. It leaves the model, files, and preferences untouched.
Check discovery with pyRevit Search later in the disposable host. Simulate project, family, and document-free contexts to check the report. Live ribbon verification is pending.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial training example. | [Task 33](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-33) development changes. |
