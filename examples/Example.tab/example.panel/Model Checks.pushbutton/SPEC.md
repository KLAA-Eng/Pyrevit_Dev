# Model Checks contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab/example.panel/Model Checks.pushbutton` |
| Tool ID | `example-model-checks` |
| Path aliases | `examples/Example.tab/example.panel/Model Checks.pushbutton`, `bundles/Example.tab/example.panel/Model Checks.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py`, `config.py`, `lib/example_model_check_settings.py` |
| Maturity | Copyable training example |
| Tool version | `v0.0` |
| Status/origin | Unreleased training example derived from the [configuration-enabled pushbutton starter](../../../_Templates/Commands/template.config.pushbutton/README.md). |
| Maintainer | Example Tools |
| Eligible parent | Panel, stack, or command group |
| Revit versions live-tested | Pending |

## Behavior and scope

Normal click reads the active project's name, number, and warning count in
that order. Blank project information is displayed as `(not set)`.
A project without warnings reports `Warnings: 0` when the field is selected.
The report is read-only.

Shift-click displays the saved selection. Save Checks persists an explicit,
nonempty selection in the `enabled_checks` option of
`BundleTraining.Example.ModelChecks`. Canceling or clearing every checkbox
preserves the saved choices. Missing or invalid choices use all three fields.

## Bundle contract

| Component | Contract |
| --- | --- |
| [script.py](script.py) and [bundle.yaml](bundle.yaml) | The script title matches the YAML title. The script version matches the tooltip and SPEC tool version. |
| [config.py](config.py) | Runs independently when the user Shift-clicks the ribbon button. |
| [lib/example_model_check_settings.py](lib/example_model_check_settings.py) | Shares saved setting keys and restores the default field list when saved values are absent or unusable. |
| Availability | `doc-project` enables the command in a Revit project. |
| [help.html](help.html) and ribbon artwork | F1 opens local help. pyRevit loads the matching ribbon icon. |

See the [README](README.md) for the user workflow and [AGENTS.md](AGENTS.md)
for implementation guidance.

## Validation

### Automated checks

- Validate the metadata with `scripts.check_tool_metadata.validate_bundle`.
- Compile the Python entry points and settings module with the target IronPython engine.
- Run `python -m unittest discover -s tests -p bundle_training_test.py` to check
  placement in the example panel.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Run without saved settings | The report includes all three fields. |
| Shift-click, save a subset, and run again | The report includes the saved fields in their original order. |
| Reopen settings, then cancel or try saving an empty selection | The saved fields stay intact. |
| Select Warnings in a project without warnings | The report includes `Warnings: 0`. |
| Hover over the command and press F1 | pyRevit opens the local help page. |

Record the Revit and pyRevit versions with live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added a project report with saved Shift-click settings. | Pending Git record for this example. `9757158` records the source starter. |

[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)
