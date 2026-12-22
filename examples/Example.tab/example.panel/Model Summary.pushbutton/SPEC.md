# Model Summary contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab/example.panel/Model Summary.pushbutton` |
| Tool ID | `example-model-summary` |
| Path aliases | `examples/Example.tab/example.panel/Model Summary.pushbutton`, `bundles/Example.tab/example.panel/Model Summary.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Maturity | Copyable training example |
| Tool version | `v0.0` |
| Status/origin | Unreleased training example derived from the [default pushbutton starter](../../../_Templates/Commands/template.pushbutton/README.md). |
| Maintainer | Example Tools |
| Eligible parent | Panel, stack, or command group |
| Revit versions live-tested | Pending |

## Behavior and scope

Normal click prints the active document title and its level count. The
`show_active_view` setting in the `BundleTraining.Example.PanelSettings`
section defaults to `True` and adds the active view name when one is
available. [Panel Settings](../Panel%20Settings.panelbutton/README.md)
updates this setting when included in the panel. Access to the project
is read-only.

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
| Open a project and click Model Summary | Output shows the document title, level count, and active view. |
| Set Panel Settings to No and click again | Output shows the title and level count. |
| Switch to a family document | Model Summary is disabled. |
| Hover over the command and press F1 | pyRevit opens the local help page. |

Record the Revit and pyRevit versions with live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added a read-only project and level summary. | Pending Git record for this example. `25bf5e0` records the source starter. |

[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)
