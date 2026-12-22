# Bundle Guide contract

| Field | Contract |
| --- | --- |
| Tool ID | `training-bundle-guide` |
| Path aliases | `bundles/Example.tab/Review.panel/Review Tools.stack/Reference.pulldown/Bundle Guide.urlbutton` |
| Version inputs | `bundle.yaml` |
| Tool version | `v0.0` |
| Status/origin | Unreleased original Drawing Review Lab example. |
| Baseline | Installed pyRevit 7.0.0.26278. |

## Loader and behavior

The parent layout lists the exact folder stem `Bundle Guide`.
`bundle.yaml` supplies title, author, versioned tooltip, and the `hyperlink` that the URL bundle opens. There is no script entry point.
[README.md](README.md) covers use. [AGENTS.md](AGENTS.md) covers maintenance.

The destination is the public pyRevit UI bundle reference. This example demonstrates a metadata-only command inside a menu.

The action opens the browser and leaves the Revit document unchanged. It requires an accessible destination. Browser and network failures are handled by the browser or host.

[pyRevit UI bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/ui-bundles/) · [Task 14](../../../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-14)

## Verification

Check the YAML destination and absence of a command script statically. Browser execution awaits a disposable host.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Adds the Bundle Guide example. | Task 14 development changes. |
