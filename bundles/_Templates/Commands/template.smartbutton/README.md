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
| [on.png](on.png) and [off.png](off.png) | Green and orange cone artwork for a stateful copy. |
| [SPEC.md](SPEC.md) | Defines placement, behavior, and verification checks. |
| [AGENTS.md](AGENTS.md) | Guides coding agents working with the starter. |

In a stateful copy, call `script.toggle_icon(state)` with the current Boolean
state to select the bundled icon. The starter’s click action prints its
message. [KLCode ribbon icon library](../../../../lib/_icons/ribbon/)
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#smart-button-command-bundle)

## Related templates

- [Default pushbutton](../template.pushbutton/README.md) runs a command from a standard ribbon button.
- [Pushbutton with Config](../template.config.pushbutton/README.md) provides a separate Shift-click settings action.
