# Smartbutton Template

## What it is

A pyRevit smartbutton initializes itself when Revit builds the ribbon. Use it to set a button’s title, icon, or availability at startup.

## Revit behavior

The starter sets its ribbon title without requiring an open project. A normal click prints `Name smartbutton ran.` in the pyRevit output window.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.py](script.py) | Sets the title at ribbon build time and prints the click message. |
| [bundle.yaml](bundle.yaml) | Defines the command title, tooltip, and author. |
| [SPEC.md](SPEC.md) | Defines placement, behavior, and verification checks. |
| [AGENTS.md](AGENTS.md) | Guides coding agents working with the starter. |

Custom artwork is optional. Stateful variants can add `on.png` and `off.png` for their two states.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#smart-button-command-bundle)

## Related templates

- [Default pushbutton](../template.pushbutton/README.md) runs a command from a standard ribbon button.
- [Pushbutton with Config](../template.config.pushbutton/README.md) provides a separate Shift-click settings action.
