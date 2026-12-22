# Sheet Report

## What it is

A report command that lists sheets in the active Revit project.

## Revit behavior

Choose Sheet Report from the Reports menu in an open project. The report
lists each non-placeholder sheet number and name in sheet-number order.
The report covers the active project. A project with no non-placeholder
sheets displays a message in pyRevit output.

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
[Ribbon icon library](../../../../../../lib/_icons/ribbon/)

## Related template

[Generic pushbutton starter](../../../../../_Templates/Commands/template.pushbutton/README.md)
