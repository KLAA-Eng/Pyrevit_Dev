# Panel Settings

## What it is

A panel button that saves a Model Summary preference from the configuration arrow.

## Revit behavior

Click the panel configuration arrow to choose whether Model Summary shows
the active view. Yes includes it, No hides it, and Cancel keeps the previous
choice. [Model Summary](../Model%20Summary.pushbutton/README.md)
includes the active view by default.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.py](script.py) | Runs the command and defines its title and version. |
| [bundle.yaml](bundle.yaml) | Defines the title, tooltip, and author. |
| [SPEC.md](SPEC.md) | Defines the bundle contract and validation. |
| [AGENTS.md](AGENTS.md) | Guides coding agents working with the bundle. |

## Related template

[Generic panel configuration launcher starter](../../../_Templates/Commands/template.panelbutton/README.md)
