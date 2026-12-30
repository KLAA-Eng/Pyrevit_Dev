# Place Lumber Family contract

## Identity

| Field | Value |
| --- | --- |
| Bundle type | `.content` |
| Tool ID | `example-place-lumber-family` |
| Path aliases | `examples/Example.tab/example.panel/Review Tools.stack/References.pulldown/Place Lumber Family.content`, `bundles/Example.tab/example.panel/Review Tools.stack/References.pulldown/Place Lumber Family.content` |
| Version inputs | `bundle.yaml`, `Dimension_Lumber_Framing.rfa` |
| Tool version | `v0.0` |
| Status/origin | Unreleased. Adapted from the content button starter with its original family. |
| Maintainer | Example Tools |
| pyRevit reference profile | 7.0.0.26278 baseline |
| Parent in this example | `References.pulldown` |
| Revit versions live-tested | Pending |

## Behavior and scope

With a compatible project open in a suitable view, pyRevit resolves the
family file, loads it when needed, and starts placement. Esc ends the
placement session. The loaded family and instances already placed can remain
in the project.

## Bundle contract

| Component | Contract |
| --- | --- |
| `content` | Points to the primary family file relative to the command directory. |
| `Dimension_Lumber_Framing.rfa` | The Structural Framing family copied unchanged from the starter. The source file header identifies Revit 2021.1.7. Use a Revit host that can open or upgrade it. |
| Alternate family | A copy can add a second compatible family and set `content_alt` for Shift-click. |

The local filename is neutral. The supplied family data and its embedded
metadata are retained.

[Content button starter contract](../../../../../_Templates/Commands/template.content/SPEC.md)

## Validation

- Parse `bundle.yaml`, validate the bundle metadata, and resolve `content` to
  the local family. Compare its checksum to the starter asset.
- In a compatible test project, choose Place Lumber Family from References,
  place an instance, and press Esc. Verify the framing instance and loaded
  family in the model. Record the host versions.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added placement for the bundled lumber framing family. | `038f4b8` records the starter in the catalog. `2a3fee2` adds the supplied family. This example's first commit is pending. |
