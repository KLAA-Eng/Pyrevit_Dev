# Place Training Marker contract

| Field | Value |
| --- | --- |
| Tool ID | `drawing-review-lab-place-training-marker` |
| Path aliases | `bundles/Example.tab/Integrations.panel/Place Training Marker.content` |
| Version inputs | `bundle.yaml`, original `Training Marker.rfa` (pending) |
| Status/origin | Original Drawing Review Lab example, unreleased. |
| Tool version | `v0.0` |

## Loader and payload

The direct `.content` child uses YAML `content` to resolve `Training Marker.rfa` relative to this bundle. The target is a non-hosted Generic Model authored in Revit 2026.5. The YAML's `min_revit_version` expresses the host year. No version-selection fallback or alternate family is needed. The host owns the placement prompt.

[bundle.yaml](bundle.yaml) contains metadata, [README.md](README.md) contains use and prerequisites, and [AGENTS.md](AGENTS.md) contains maintenance guidance. [pyRevit content contract](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/command-bundles/#content-button-bundle)

## Effects and verification

Loading and placing the family can modify the project. Escape exits placement and may leave an already loaded family or placed instances. A missing fixture leaves execution unavailable.

The relative path, bundle metadata, and recipe are statically verifiable. Record asset availability after authoring. Verify project placement in a disposable host.

## Main-delivery history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Initial fictional training command. | `20cf3e6` is the recorded training baseline. |
