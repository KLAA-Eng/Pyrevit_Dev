# Model Checks

## What it is

A pushbutton that demonstrates separate normal-click and Shift-click actions.

## Revit behavior

In an open project, click Model Checks to report the project name, project
number, and warning count. The first run includes all three fields.
Shift-click opens Model Check Settings. Select the fields you want and
choose Save Checks. Canceling or trying to save an empty selection keeps
the previous choices.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.py](script.py) | Runs the command and defines its title and version. |
| [config.py](config.py) | Opens settings on Shift-click and saves the chosen fields. |
| [lib/example_model_check_settings.py](lib/example_model_check_settings.py) | Shares available fields and configuration keys. |
| [bundle.yaml](bundle.yaml) | Defines the title, tooltip, and author. |
| [help.html](help.html) | Provides local help for the ribbon command. |
| `icon.png` and `icon.dark.png` | Provide light- and dark-theme ribbon artwork. |
| [SPEC.md](SPEC.md) | Defines the bundle contract and validation. |
| [AGENTS.md](AGENTS.md) | Guides coding agents working with the bundle. |

## Help

Hover over the command and press F1 to open [help.html](help.html).

## Ribbon icons

The included icons supply light- and dark-theme artwork.
[Ribbon icon library](../../../../lib/_icons/ribbon/)

## Related template

[Generic configuration-enabled pushbutton starter](../../../_Templates/Commands/template.config.pushbutton/README.md)
