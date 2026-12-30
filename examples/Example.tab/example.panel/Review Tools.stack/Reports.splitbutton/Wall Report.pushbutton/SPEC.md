# Wall Report contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab/example.panel/Review Tools.stack/Reports.splitbutton/Wall Report.pushbutton` |
| Tool ID | `example-wall-report` |
| Path aliases | `examples/Example.tab/example.panel/Review Tools.stack/Reports.splitbutton/Wall Report.pushbutton`, `bundles/Example.tab/example.panel/Review Tools.stack/Reports.splitbutton/Wall Report.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Maturity | Copyable training example |
| Tool version | `v0.0` |
| Status/origin | Unreleased training example derived from the [default pushbutton starter](../../../../../_Templates/Commands/template.pushbutton/README.md). |
| Maintainer | Example Tools |
| Eligible parent | Panel, stack, or command group |
| Revit versions live-tested | Pending |

## Behavior and scope

The command reads wall instances from the active project, groups them by
family and type name, and prints the count for each group sorted by family
and type. A wall without a resolved type is counted as `Unknown family /
Unknown type`. The collector reads the active project only. An empty
wall collection prints an informational message.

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
| Choose Wall Report in a project with walls | Output shows the count for each wall family and type. |
| Run in a project without walls | Output reports that the project has no walls. |
| Switch to a family document | Wall Report is unavailable. |
| Hover over the command and press F1 | pyRevit opens the local help page. |

Record the Revit and pyRevit versions with live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added a wall count by family and type. | Pending Git record for this example. `25bf5e0` records the source starter. |

[Repository tool versioning](../../../../../../docs.ai/TOOL_VERSIONING.md)
