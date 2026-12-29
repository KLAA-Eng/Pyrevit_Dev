# Dynamo pushbutton

## What it is

A Dynamo pushbutton runs a Dynamo graph from the Revit ribbon. Use this bundle
as a reference when moving a graph into a pyRevit command.

## Revit behavior

pyRevit passes `script.dyn` to the installed Dynamo for Revit runtime. The
bundled graph is a legacy view-template example recorded in Dynamo 2.2. It
includes archi-lab and embedded Python nodes. Validate those dependencies and
the graph’s effects in a disposable project before using it.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.dyn](script.dyn) | Dynamo graph launched from the ribbon. |
| [bundle.yaml](bundle.yaml) | Ribbon metadata and Dynamo engine settings. |
| `icon.png` | Ribbon artwork. |
| [SPEC.md](SPEC.md) | Technical contract and verification scenarios. |
| [AGENTS.md](AGENTS.md) | Instructions for adapting the example. |

## Related templates

- [Default pushbutton template](../template.pushbutton/README.md) shows the shared bundle format.
- [Pushbutton with config.py](../template.config.pushbutton/README.md) demonstrates a separate settings action.
