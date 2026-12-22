# Open pyRevit Guide contract

## Identity

| Field | Value |
| --- | --- |
| Bundle type | `.urlbutton` |
| Tool ID | `example-open-pyrevit-guide` |
| Path aliases | `examples/Example.tab/example.panel/Review Tools.stack/References.pulldown/Open pyRevit Guide.urlbutton`, `bundles/Example.tab/example.panel/Review Tools.stack/References.pulldown/Open pyRevit Guide.urlbutton` |
| Version inputs | `bundle.yaml` |
| Tool version | `v0.0` |
| Status/origin | Unreleased. Adapted from the URL button starter. |
| Maintainer | Example Tools |
| pyRevit reference profile | 7.0.0.26278 baseline |
| Parent in this example | `References.pulldown` |
| Revit versions live-tested | Pending |

## Behavior and scope

The loader passes the `hyperlink` in `bundle.yaml` to the workstation's default
browser. A browser association and access to the documentation site are
required to reach the page.

## Bundle contract

`hyperlink` is an absolute HTTPS URL for the pyRevit 7.0 extension reference.
pyRevit handles the normal click using bundle metadata. A copy can set
`help_url` separately for contextual help.

[URL button starter contract](../../../../../_Templates/Commands/template.urlbutton/SPEC.md)

## Validation

- Parse `bundle.yaml`, validate the bundle metadata, and confirm that
  `hyperlink` has a scheme and host.
- In a compatible host, choose Open pyRevit Guide from References and confirm
  the reference opens in the default browser. Record the host versions.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added a link to the pyRevit 7.0 extension reference. | `038f4b8` records the starter in its current catalog path. This example's first commit is pending. |
