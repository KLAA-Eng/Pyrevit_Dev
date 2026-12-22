# Link button starter

## What it is

A `.linkbutton` gives a command from an existing Revit add-in a place on the
pyRevit ribbon. Use it when the add-in is already loaded in Revit.

## Revit behavior

The add-in must be loaded before pyRevit builds the ribbon. A normal click
runs the configured external command. The sample DLL and class names show
where to put the loaded add-in's values.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the ribbon metadata and identifies the loaded add-in and command. |
| Loaded Revit add-in | Supplies the assembly, external command, and any custom availability handler. |
| [SPEC.md](SPEC.md) | Technical contract and verification. |
| [AGENTS.md](AGENTS.md) | Guidance for adapting and checking the bundle. |

## Ribbon icons

Add `icon.png` for the light ribbon and `icon.dark.png` for the dark ribbon.
`icon.png` serves both themes when the dark variant is absent.
[KLCode ribbon icon library](../../../../lib/_icons/ribbon/)

## Related templates

- [Invoke button](../template.invokebutton/README.md) loads a compatible DLL provided with the extension.
