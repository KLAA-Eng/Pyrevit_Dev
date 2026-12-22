# Run Dynamo Graph

## What it is

A Dynamo pushbutton that passes a bundled graph to Dynamo for Revit. The
graph uses a Code Block to calculate `20 + 22` and a Watch node to show
`42`. It uses built-in Dynamo nodes and makes no model changes.

## Revit behavior

Open a Revit project with Dynamo for Revit installed. The reference setup
uses Revit 2024, Dynamo 2.19.3, and pyRevit 7.0.

With Dynamo closed, a normal click runs the graph in the background.
**Ctrl-click** runs the command in pyRevit debug mode and opens the graph
in the Dynamo for Revit window. Its Watch node shows `42`. The graph is
saved in Automatic mode. You can also inspect it by opening
[script.dyn](script.dyn) directly in Dynamo for Revit.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.dyn](script.dyn) | Built-in Code Block and Watch nodes. |
| [bundle.yaml](bundle.yaml) | Ribbon metadata, document context, and Dynamo execution settings. |
| `icon.png` and `icon.dark.png` | Light- and dark-theme ribbon artwork. |
| [SPEC.md](SPEC.md) | Technical contract and validation. |
| [AGENTS.md](AGENTS.md) | Guidance for editing the example. |

[Dynamo pushbutton starter](../../../_Templates/Commands/template.dyn.pushbutton/README.md)
