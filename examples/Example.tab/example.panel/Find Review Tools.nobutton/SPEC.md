# Find Review Tools contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab/example.panel/Find Review Tools.nobutton` |
| Tool ID | `example-find-review-tools` |
| Path aliases | `examples/Example.tab/example.panel/Find Review Tools.nobutton`, `bundles/Example.tab/example.panel/Find Review Tools.nobutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Maturity | Copyable training example |
| Tool version | `v0.0` |
| Status/origin | Unreleased training example derived from the [Search-only command starter](../../../_Templates/Commands/template.nobutton/README.md). |
| Maintainer | Example Tools |
| Eligible parent | Direct panel child |
| Revit versions live-tested | Pending |

## Behavior and scope

Running the command from pyRevit Search prints the locations and purposes
of Model Summary, Model Checks, Wall Report, and Sheet Report. The guide
also points to Shift-click settings and the panel configuration arrow.
The command can run without a project document.

## Bundle contract

| Component | Contract |
| --- | --- |
| [script.py](script.py) and [bundle.yaml](bundle.yaml) | The script title matches the YAML title. The script version matches the tooltip and SPEC tool version. |
| Placement and assets | `zero-doc` allows the guide to run without a project. The command stays out of the visible panel layout. |

See the [README](README.md) for the user workflow and [AGENTS.md](AGENTS.md)
for implementation guidance.

## Validation

### Automated checks

- Validate the metadata with `scripts.check_tool_metadata.validate_bundle`.
- Compile the Python entry point with the target IronPython engine.
- Run `python -m unittest discover -s tests -p bundle_training_test.py` to check
  placement in the example panel.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Load the bundle under a panel | pyRevit Search can find Find Review Tools. |
| Run the command without a project open | Output prints the guide to the model review tools. |

Record the Revit and pyRevit versions with live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added a Search-only guide to the model review commands. | Pending Git record for this example. `c065a42` records the source starter. |

[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)
