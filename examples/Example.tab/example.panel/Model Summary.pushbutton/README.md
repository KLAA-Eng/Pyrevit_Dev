# Model Summary

## What it is

A pushbutton that summarizes the active Revit project.

## Revit behavior

The command reads the active project title and number of levels. By default,
it also shows the active view name when one is available. The panel
configuration arrow can hide or show the active view in later summaries.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.py](script.py) | Runs the command and defines its title and version. |
| [bundle.yaml](bundle.yaml) | Defines the title, tooltip, and author. |
| [help.html](help.html) | Provides local help for the ribbon command. |
| `icon.png` and `icon.dark.png` | Provide ribbon artwork. |
| [SPEC.md](SPEC.md) | Defines the bundle contract and validation. |
| [AGENTS.md](AGENTS.md) | Guides coding agents working with the bundle. |

## Help

Hover over the command and press F1 to open [help.html](help.html).

## Ribbon icons

The included icons supply light- and dark-theme artwork.
[Ribbon icon library](../../../../lib/_icons/ribbon/)

## Related template

[Generic normal-click pushbutton starter](../../../_Templates/Commands/template.pushbutton/README.md)
