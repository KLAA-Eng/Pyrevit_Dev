# Panel Settings contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab/example.panel/Panel Settings.panelbutton` |
| Tool ID | `example-panel-settings` |
| Path aliases | `examples/Example.tab/example.panel/Panel Settings.panelbutton`, `bundles/Example.tab/example.panel/Panel Settings.panelbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Maturity | Copyable training example |
| Tool version | `v0.0` |
| Status/origin | Unreleased training example derived from the [panel-button starter](../../../_Templates/Commands/template.panelbutton/README.md). |
| Maintainer | Example Tools |
| Eligible parent | Direct panel child, one configuration launcher per panel |
| Revit versions live-tested | Pending |

## Behavior and scope

The panel configuration arrow opens a Revit task dialog. Yes or No writes a
boolean to `show_active_view` in `BundleTraining.Example.PanelSettings`
in pyRevit user settings. Canceling or closing the dialog exits before opening
the configuration section. [Model Summary](../Model%20Summary.pushbutton/README.md)
reads the value and defaults to showing the active view. The command saves
a user preference and makes no changes to the Revit project.

## Bundle contract

| Component | Contract |
| --- | --- |
| [script.py](script.py) and [bundle.yaml](bundle.yaml) | The script title matches the YAML title. The script version matches the tooltip and SPEC tool version. |
| Placement and assets | pyRevit supplies the panel configuration arrow and manages availability. |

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
| Load the bundle directly under a panel | The panel has a configuration arrow. |
| Choose Yes or No and run Model Summary | The active view is shown or hidden as selected. |
| Cancel or close the dialog | The saved preference stays intact. |

Record the Revit and pyRevit versions with live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added an active-view display preference for Model Summary. | Pending Git record for this example. `c065a42` records the source starter. |

[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)
