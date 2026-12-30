# Sheet Report contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab/example.panel/Review Tools.stack/Reports.splitbutton/Sheet Report.pushbutton` |
| Tool ID | `example-sheet-report` |
| Path aliases | `examples/Example.tab/example.panel/Review Tools.stack/Reports.splitbutton/Sheet Report.pushbutton`, `bundles/Example.tab/example.panel/Review Tools.stack/Reports.splitbutton/Sheet Report.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Maturity | Copyable training example |
| Tool version | `v0.0` |
| Status/origin | Unreleased training example derived from the [default pushbutton starter](../../../../../_Templates/Commands/template.pushbutton/README.md). |
| Maintainer | Example Tools |
| Eligible parent | Panel, stack, or command group |
| Revit versions live-tested | Pending |

## Behavior and scope

The command collects `ViewSheet` elements in the active project, excludes
placeholder sheets, and prints each sheet number and name in sheet-number
order. The collector reads the active project only. When no regular sheets
are present, the command prints an informational message.

## Bundle contract

| Component | Contract |
| --- | --- |
| [script.py](script.py) and [bundle.yaml](bundle.yaml) | The script title matches the YAML title. The script version matches the tooltip and SPEC tool version. |
| Availability | `doc-project` enables the command in a Revit project. |
| [help.html](help.html) and ribbon artwork | F1 opens local help. pyRevit loads the matching ribbon icon. |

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
| Choose Sheet Report in a project with regular and placeholder sheets | Output shows regular sheets by number with their names. |
| Run in a project with only placeholder sheets | Output reports that the project has no non-placeholder sheets. |
| Switch to a family document | Sheet Report is unavailable. |
| Hover over the command and press F1 | pyRevit opens the local help page. |

Record the Revit and pyRevit versions with live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added a sheet number and name report. | Pending Git record for this example. `25bf5e0` records the source starter. |

[Repository tool versioning](../../../../../../docs.ai/TOOL_VERSIONING.md)
