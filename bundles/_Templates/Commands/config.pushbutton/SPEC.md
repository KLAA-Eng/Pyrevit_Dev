# Pushbutton with Config contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `bundles/_Templates/Commands/config.pushbutton` |
| Tool ID | `config-pushbutton-starter` |
| Path aliases | `bundles/_Templates/Commands/config.pushbutton`, `bundles/_Templates/config.pushbutton`, formerly `bundles/_Templates/with_config-xx.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py`, `config.py`, `lib/model_check_settings.py` |
| Maturity | Copyable training template |
| Tool version | `v0.0` |
| Status/origin | Unreleased refinement of the legacy model-check pushbutton with configuration. |
| Maintainer | KL&A |
| Revit versions live-tested | Pending |

## Workflow and files

| File | What it does |
| --- | --- |
| [script.py](script.py) | Reports the enabled checks in project-name, project-number, and warning-count order. It centers its output and closes other pyRevit output windows. |
| [config.py](config.py) | Shows the saved checks and updates them when the user saves a nonempty selection. Canceling or clearing every checkbox preserves the previous choice. |
| [lib/model_check_settings.py](lib/model_check_settings.py) | Shares the check list and `qc` option key between both entry points. Missing or invalid choices use all three checks. |
| [bundle.yaml](bundle.yaml) | Declares the localized title and tooltip, author, and project-only availability. |
| [help.html](help.html) | Explains how to choose checks and run the report. |
| `icon.png` | Existing ribbon artwork. |

Both actions are available in an open Revit project. The normal click reads
the project and writes a report to pyRevit output. Shift-click writes the
selected checks to the command's pyRevit user settings. The warning count
includes zero when the project has no warnings.

## Validation

Compile both Python entry points with the target IronPython engine. In a
Revit project, verify the default report, a saved subset, cancellation,
an attempt to clear all choices, and a zero-warning project.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Formatted the config starter and corrected preference handling. | `20cf3e6` records the legacy source path. The rename and refinement are in the working diff. |

[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)
