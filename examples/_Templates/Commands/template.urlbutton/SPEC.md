# URL button starter contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/Commands/template.urlbutton` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `examples/_Templates/Commands/template.urlbutton`, `bundles/_Templates/Commands/template.urlbutton`, `bundles/_Templates/Commands/Name.urlbutton`, `bundles/_Templates/Name.urlbutton` |
| Version inputs | `bundle.yaml` |
| Tool version | `v0.0` |
| Status/origin | Unreleased. Original generic training starter. |
| Maintainer | KL&A |
| pyRevit reference profile | 7.0.0.26278 baseline |
| Revit versions live-tested | Pending |

## Behavior and scope

The command hands the configured `hyperlink` to the default browser. Revit
model data stays unchanged. An absent or invalid destination prevents
navigation.

## Bundle contract

Use a named copy under an eligible panel, stack, or command group. Set the
tooltip version to the tool version recorded below.

| Component | Contract |
| --- | --- |
| `hyperlink` | Required absolute URL with a scheme. |
| `help_url` | Optional contextual help destination, separate from the normal click. |
| Entry point | pyRevit handles the link directly through metadata. |

[pyRevit bundle documentation](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/command-bundles/#url-button-bundle)

## Validation

### Automated checks

- Parse `bundle.yaml` and run `scripts.check_tool_metadata.validate_bundle`
  against the starter from the repository root.
- Check that `hyperlink` is an absolute URL and that the starter uses the
  metadata-only entry point.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Click the starter from the ribbon. | The default browser opens the configured reference. |

Record the Revit and pyRevit versions with the live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Added the generic URL button starter. | `3c57f62` added the starter. `9757158` records its move. |
