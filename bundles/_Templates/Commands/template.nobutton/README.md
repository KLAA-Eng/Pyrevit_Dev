# No-button Template

## What it is

A pyRevit no-button bundle exposes a command through pyRevit Search. Use it for a tool that people can find by name without taking up ribbon space.

## Revit behavior

Find the starter by its command title in pyRevit Search. Running it prints `Name no-button starter ran.` in the pyRevit output window.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.py](script.py) | Prints the starter message when the user runs the Search result. |
| [bundle.yaml](bundle.yaml) | Defines the command title, tooltip, and author. |
| [SPEC.md](SPEC.md) | Defines placement, behavior, and verification checks. |
| [AGENTS.md](AGENTS.md) | Guides coding agents working with the starter. |

Omit this command from the panel’s visible `layout`. The bundle needs no ribbon artwork.
[pyRevit bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#no-button-bundle)

## Related templates

- [Default pushbutton](../template.pushbutton/README.md) runs a command from a standard ribbon button.
- [Pushbutton with Config](../template.config.pushbutton/README.md) provides a separate Shift-click settings action.
