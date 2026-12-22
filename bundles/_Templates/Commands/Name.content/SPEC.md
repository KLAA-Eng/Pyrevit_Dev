# Place a Revit family contract

| Field | Value |
| --- | --- |
| Tool ID | `replace-with-stable-content-id` |
| Path aliases | `bundles/_Templates/Commands/Name.content`, `bundles/_Templates/Name.content` |
| Version inputs | `bundle.yaml` |
| Status/origin | Generic training starter, unreleased. |
| Tool version | `v0.0` |

## Loader and payload

The `.content` loader resolves the `content` key to an existing `.rfa` path relative to the bundle or to an absolute path. Prefer an explicit, portable relative path. `content_alt`, when supplied, allows a different family for Shift-click. The historical fallback includes `content.rfa` and `content_*.rfa`; a version-shaped name alone does not establish a matching Revit version. The generic starter has no executable script or family asset.

[README.md](README.md) explains use, [AGENTS.md](AGENTS.md) explains copying, and [bundle.yaml](bundle.yaml) supplies the loader metadata. Eligible parent placement is a panel, stack, or command group.

## Effects and verification

The loader can load the family and prompts for placement. Placing an instance modifies the active project. Escape ends placement and can leave the family loaded or earlier placements in the project. A missing or incompatible fixture leaves execution pending.

The starter has a static metadata contract. Verify the supplied fixture and execution in the copied bundle's target host. [pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/command-bundles/#content-button-bundle)

## Main-delivery history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial training contract. | `20cf3e6` is the recorded training baseline. |
