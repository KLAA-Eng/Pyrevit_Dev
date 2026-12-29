# Panel button Template

## What it is

A pyRevit panel button runs a command from the configuration arrow at the corner of a ribbon panel. Use it for tools that manage settings for that panel.

## Revit behavior

The arrow opens a question about a sample preference. Yes enables it and No disables it. Canceling or closing the dialog keeps the previous value.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.py](script.py) | Shows the settings dialog and saves an explicit choice. |
| [bundle.yaml](bundle.yaml) | Defines the command title, tooltip, and author. |
| [SPEC.md](SPEC.md) | Defines placement, behavior, and verification checks. |
| [AGENTS.md](AGENTS.md) | Guides coding agents working with the starter. |

pyRevit supplies the standard arrow and sets availability automatically. The panel button ignores custom `context` directives.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#panel-button-bundle)

## Related templates

- [Default pushbutton](../template.pushbutton/README.md) runs a command from a standard ribbon button.
- [Pushbutton with Config](../template.config.pushbutton/README.md) provides a separate Shift-click settings action.
