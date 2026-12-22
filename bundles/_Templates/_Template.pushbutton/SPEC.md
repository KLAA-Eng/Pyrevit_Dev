# Pushbutton Template contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `bundles/_Templates/_Template.pushbutton` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `bundles/_Templates/_Template.pushbutton`, formerly `KL&A Tools_dev.tab/05 DevSandbox.panel/_Templates/_Template.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py`, `config.py` |
| Maturity | Copyable training template |
| Tool version | `v2.3` |
| Status/origin | Unreleased training template derived from the KL&A DevSandbox starter credited to Erik Frits and KL&A. The displayed authors and door-review workflow are fictional. |
| Maintainer | KL&A |
| Revit versions live-tested | Pending |

## Workflow and files

| File | What it does |
| --- | --- |
| [script.py](script.py) | Reads the active document and prints the Alt-click source-folder shortcut. |
| [bundle.yaml](bundle.yaml) | Declares the title, authors, tooltip, version range, and availability. `context: selection` requires at least one selected element. The title and tooltip version match the script metadata. |
| [config.py](config.py) | Opens sample settings on Shift-click. Yes enables the command-local `include_note` preference. No disables it. Cancel or closing the dialog preserves the previous value. |
| [help.html](help.html) | Local example help page with the fictional door-review workflow and the actions available in the starter. The bundle has a separate example `help_url`. |
| `icon.png`, `icon.dark.png` | Existing light and dark ribbon artwork. |
| [README.md](README.md), [AGENTS.md](AGENTS.md) | Copy workflow and implementation guidance. |

The canonical bundle lives outside the UI extension tree. To run a copy in
Revit, place it under an eligible panel, stack, or command group and use a
discoverable folder stem. The sample metadata declares Revit 2024 through
2027. The configured availability and the script's document access apply
when running the copy in a project. Normal click prints the hint. Shift-click
opens a dialog and writes the preference only when the user chooses Yes or No.
[pyRevit 7.0 bundle files](https://docs.pyrevitlabs.io/7.0/extensions/#bundle-files)

## Validation

Use the bundle training and tool metadata checks for the canonical template.
Compile Python entry points using the target IronPython engine. For a copied
command, record the exact Revit version and results of testing ribbon
availability, normal click, Shift-click settings, and any implemented model
workflow.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v2.3` | Unreleased | 10.02.2026 | Adopted the example title, metadata, and help content for the canonical template. | `25bf5e0` records the template example and bundled help. |

The tooltip shows three fictional updates as a formatting example. This
table records the template’s Git evidence. When copying the starter, use
the new command's identity, version inputs, and delivery history.
[Repository tool versioning](../../../docs.ai/TOOL_VERSIONING.md)
