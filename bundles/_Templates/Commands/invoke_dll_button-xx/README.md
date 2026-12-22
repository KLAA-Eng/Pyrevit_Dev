# Legacy invoke DLL example

## What it is

This folder preserves a compiled-command example. For a new ribbon button that
invokes an external command, start with the [invoke button
template](../Name.invokebutton/README.md).

## Revit behavior

The folder name is a reference label. A pyRevit ribbon bundle uses the
`.invokebutton` suffix. The supplied DLL declares `AliTpyRevitConcepts.Command`;
its behavior and host compatibility need to be verified before loading it.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Example assembly and command-class metadata. |
| [bin/](bin/) | Contains the retained example assembly. |
| `icon.png` | Ribbon artwork. |
| [SPEC.md](SPEC.md) | Technical contract and verification scenarios. |
| [AGENTS.md](AGENTS.md) | Instructions for adapting the example. |

## Related templates

- [Default pushbutton template](../_Template.pushbutton/README.md) shows the shared bundle format.
- [Pushbutton with config.py](../config.pushbutton/README.md) demonstrates a separate settings action.
