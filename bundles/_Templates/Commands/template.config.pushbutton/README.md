# Pushbutton with Config

## What it is

A pyRevit pushbutton can run a separate configuration script when
Shift-clicked. Use this starter when users need settings they can change
independently of the main action.

## Revit behavior

In an open project, click the button to report the project name, project
number, and warning count. Shift-click opens Model Check Settings so you can
choose which fields appear. The first run includes all three fields.
Canceling or trying to save an empty selection keeps the previous choices.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.py](script.py) | Runs the normal-click report. |
| [config.py](config.py) | Opens Shift-click settings and saves the chosen checks. |
| [lib/model_check_settings.py](lib/model_check_settings.py) | Shares the available checks and saved setting key. |
| [bundle.yaml](bundle.yaml) | Sets the title, tooltip, author, and project-only availability. |
| [help.html](help.html) | Explains how to choose checks and run the report. |
| `icon.png` | Supplies the ribbon artwork. |
| [SPEC.md](SPEC.md) | Defines settings behavior and verification checks. |
| [AGENTS.md](AGENTS.md) | Guides coding agents working with the starter. |

## Help

Hover over the button and press F1 to open the bundled help page. Set
`help_url` in `bundle.yaml` to use online help.

## Ribbon icons

Choose artwork from the [KLCode ribbon icon library](../../../../lib/_icons/ribbon/).
The starter uses `icon.png` in both themes. Add `icon.dark.png` for separate
dark-ribbon artwork.
[pyRevit ribbon icon documentation](https://docs.pyrevitlabs.io/7.0/theming/#ribbon-icons)

## Related templates

- [Default pushbutton](../template.pushbutton/README.md) provides a normal-click action.
- [Panel button](../template.panelbutton/README.md) opens settings from the panel configuration arrow.
