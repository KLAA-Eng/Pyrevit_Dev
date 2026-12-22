# Content button starter contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/Commands/template.content` |
| Tool ID | `replace-with-stable-content-id` |
| Path aliases | `examples/_Templates/Commands/template.content`, `bundles/_Templates/Commands/template.content`, `bundles/_Templates/Commands/Name.content`, `bundles/_Templates/Name.content` |
| Version inputs | `bundle.yaml`, `Dimension_Lumber_Framing_KLAA_14SE.rfa` |
| Tool version | `v0.0` |
| Status/origin | Unreleased. Original generic training starter. |
| Maintainer | KL&A |
| pyRevit reference profile | 7.0.0.26278 baseline |
| Revit versions live-tested | Pending |

## Behavior and scope

The loader resolves `content`, loads the family if needed, and starts
placement. Placing an instance modifies the active project. Esc ends the
placement session. Previously placed instances and a loaded family can remain
in the project.

## Bundle contract

Use a named copy under an eligible panel, stack, or command group. Set the
tooltip version to the tool version recorded below.

| Component | Contract |
| --- | --- |
| `content` | Explicit path to the primary `.rfa`. Prefer a bundle-relative path for portability. |
| `content_alt` | Optional path to the alternate family for Shift-click. |
| Payload | `Dimension_Lumber_Framing_KLAA_14SE.rfa` is the supplied KL&A Structural Framing family. Its file header identifies Revit 2021.1.7. |

The loader also supports a legacy family-name fallback when the explicit path
cannot be resolved. Test the selected file for compatibility with the target
Revit version.

[pyRevit bundle documentation](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/command-bundles/#content-button-bundle)

## Validation

### Automated checks

- Parse `bundle.yaml` and run `scripts.check_tool_metadata.validate_bundle`
  against the starter from the repository root.
- Check that the `content` path resolves and the copied family matches
  the original asset. Verify the family category and Revit version.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Click with a compatible family in a suitable project view. | The requested family can be placed. |
| Press Esc after placement begins. | Placement ends. Record the loaded family or instances retained in the model. |
| Shift-click with `content_alt` configured. | The alternate family can be placed. |

Record the Revit and pyRevit versions with the live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Included the KL&A lumber framing family in the starter. | `a2d9473` added the starter. `9757158` records its move. |
