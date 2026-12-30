# Pushbutton with Config contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/Commands/template.config.pushbutton` |
| Tool ID | `config-pushbutton-starter` |
| Path aliases | `examples/_Templates/Commands/template.config.pushbutton`, `bundles/_Templates/Commands/template.config.pushbutton`, `bundles/_Templates/Commands/config.pushbutton`, `bundles/_Templates/config.pushbutton`, formerly `bundles/_Templates/with_config-xx.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py`, `config.py`, `lib/model_check_settings.py` |
| Maturity | Copyable training template |
| Tool version | `v0.0` |
| Status/origin | Unreleased refinement of the legacy model-check pushbutton with configuration. |
| Maintainer | KL&A |
| Revit versions live-tested | Pending |

## Behavior and scope

- Both actions are available in an open Revit project. The report shows the
  selected fields in project-name, project-number, and warning-count order.
  A project with no warnings reports a count of zero.
- Shift-click opens settings with the saved choices selected. Saving a nonempty
  selection updates the command’s `qc` option in pyRevit user settings.
  Canceling or clearing every checkbox preserves the previous choices.
- The report reads project information, centers its output window, and closes
  the other pyRevit output windows.

## Bundle contract

| Component | Contract |
| --- | --- |
| [script.py](script.py) and [config.py](config.py) | Normal click runs the report. Shift-click launches the separate settings script. |
| [lib/model_check_settings.py](lib/model_check_settings.py) | Shares the `qc` option and supported fields. Missing or invalid choices use all three checks. |
| [bundle.yaml](bundle.yaml) | Declares localized titles and tooltips, author, and `doc-project` availability. The English title and tooltip version match the script metadata. |
| [help.html](help.html) and `icon.png` | Supply local help and ribbon artwork. |

[pyRevit click modes](https://docs.pyrevitlabs.io/latest/build-extensions/scripting/click-modes/#shift-click-config-or-alternative-mode)

## Validation

### Automated checks

- Validate the metadata and configuration entry point with
  `python -m unittest discover -s tests -p tool_metadata_test.py`.
- Compile both scripts and the shared settings module with the target IronPython engine.
- Exercise the report and settings flows with host stubs.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Normal click before saving choices | The report includes all three fields. |
| Save a subset on Shift-click | The next report uses that subset, and settings reopen with the saved choices selected. |
| Cancel or save an empty selection | The saved choices stay intact. |
| Report warnings in a project without warnings | The report includes `Warnings: 0`. |

Record the Revit and pyRevit versions with live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Formatted the config starter and corrected preference handling. | `20cf3e6` records the legacy path. `9757158` records the current Commands bundle. |

[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)
