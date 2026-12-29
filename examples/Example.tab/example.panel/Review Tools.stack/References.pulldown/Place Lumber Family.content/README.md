# Place Lumber Family

## What it is

A `.content` button example that places a bundled structural framing
family.

## Revit behavior

In a compatible project view for structural framing, choose Place Lumber
Family from References. Revit loads the family if needed and starts
placement. Press Esc to end the placement session. The loaded family and any
instances already placed can remain in the project.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the ribbon metadata and bundle-relative family path. |
| [Dimension_Lumber_Framing.rfa](Dimension_Lumber_Framing.rfa) | Supplies the Structural Framing family. |
| [SPEC.md](SPEC.md) | Defines compatibility, placement, and verification. |
| [AGENTS.md](AGENTS.md) | Gives guidance for adapting the content button. |

[Content button starter](../../../../../_Templates/Commands/template.content/README.md)
