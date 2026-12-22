# Pushbutton starter contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `bundles/_Templates/_Template.pushbutton` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `bundles/_Templates/_Template.pushbutton`, formerly `KL&A Tools_dev.tab/05 DevSandbox.panel/_Templates/_Template.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py`, `config.py` |
| Maturity | Starter for an unreleased prototype |
| Tool version | `v0.0` |
| Status/origin | Unreleased training starter derived from the KL&A DevSandbox template credited to Erik Frits and KL&A |
| Maintainer | KL&A |
| Revit versions live-tested | Pending future host review |

## Purpose and workflow

The `.pushbutton` suffix defines a clickable pyRevit command. A normal click
invokes `script.py`. The starter prints `Pushbutton starter ran.` and then
returns. Copy it to a named bundle and adapt the metadata and action to the
new command. See the [copy workflow](README.md).

## Loader and files

| Path | Contract |
| --- | --- |
| `script.py` | Python entry point. The guarded main function prints one line. It requires no active model or selection. |
| `bundle.yaml` | Button title, author, and versioned tooltip. The title and tooltip version match `__title__` and `__version__`. |
| `icon.png`, `icon.dark.png` | Existing light- and dark-theme icons. |
| `config.py` | Optional Shift-click entry point. It shows the command-local `include_note` preference and writes it after an explicit Yes or No. Removing this file makes Shift-click fall back to `script.py`. |
| `README.md`, `AGENTS.md`, `SPEC.md` | Copy instructions, agent guidance, and technical contract. |

The loader discovers named `.pushbutton` bundles in panels, compatible stacks,
and command groups. The canonical starter lives outside the UI extension tree.
For ribbon execution, copy it to an eligible parent in an existing UI extension.
Use a stem that starts with neither `.` nor `_` and include it in the parent's
layout when applicable. [pyRevit 7.0 bundle files](https://docs.pyrevitlabs.io/7.0/extensions/#bundle-files)

## Effects and compatibility

The sample's effect is limited to one message in the pyRevit output window.
It exits immediately after printing and requires no cancellation or rollback.
The Shift-click path calls `script.get_config()` for this command's preference
section. It reads the saved choice, defaulting to disabled. Revit's task dialog
returns Yes or No before the sample updates the preference and saves the user
configuration. Cancel or closing the dialog leaves the prior value intact.
The baseline is installed pyRevit 7.0.0.26278. The script uses syntax common
to the installed IronPython engines. Model or settings operations, prerequisites,
and failure paths belong to the command that replaces this sample.

## Validation evidence

The focused training and command metadata tests passed. Installed IronPython
2.7.12 and 3.4.2 both compiled `script.py` and ran it outside Revit. The script
printed the expected line when run as the main module and stayed silent when
loaded under another module name. Live ribbon verification awaits a future
disposable host. For a
copied command, record the exact Revit version, scenario, result, and evidence
for each live test. [Task 4](../../../docs/plans/pyrevit-bundle-training-tasks.md#task-4)

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 10.02.2026 | Planned DevSandbox starter baseline. | `d6e85ac` records the move of the canonical template. |

When copying the starter, replace the placeholder ID, path aliases, version
inputs, maintainer, and version history with evidence for the copied command.
Keep extension release evidence separate from the independent tool version.
[Repository tool versioning](../../../docs.ai/TOOL_VERSIONING.md)
