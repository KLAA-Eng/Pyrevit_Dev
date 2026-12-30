# Find Review Tools

## What it is

A pyRevit Search command that explains where to find the example panel's model review tools.

## Revit behavior

Open pyRevit Search and run Find Review Tools for a short guide to the
example panel. The output lists the review commands and where to find them.
The guide can be opened without a Revit project.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.py](script.py) | Runs the command and defines its title and version. |
| [bundle.yaml](bundle.yaml) | Defines the title, tooltip, and author. |
| [SPEC.md](SPEC.md) | Defines the bundle contract and validation. |
| [AGENTS.md](AGENTS.md) | Guides coding agents working with the bundle. |

## Related template

[Generic Search-only command starter](../../../_Templates/Commands/template.nobutton/README.md)
