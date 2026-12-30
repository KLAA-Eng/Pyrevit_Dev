# Content button starter

## What it is

A `.content` button places a predefined Revit family. Use it when a ribbon
command should put a standard family into a model.

## Revit behavior

A normal click loads the family if needed and starts placement in a suitable
project view. Esc ends placement. Earlier placements and a family already
loaded during the command can remain in the project. This starter ships with the KL&A dimension lumber framing family.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the ribbon metadata and primary family path. |
| [Dimension_Lumber_Framing_KLAA_14SE.rfa](Dimension_Lumber_Framing_KLAA_14SE.rfa) | Included Structural Framing family. |
| [SPEC.md](SPEC.md) | Technical contract and verification. |
| [AGENTS.md](AGENTS.md) | Guidance for adapting and checking the bundle. |

## Ribbon icons

Add `icon.png` for the light ribbon and `icon.dark.png` for the dark ribbon.
`icon.png` serves both themes when the dark variant is absent.
[KLCode ribbon icon library](../../../../lib/_icons/ribbon/)

## Related templates

- [template.pushbutton](../template.pushbutton/README.md) runs a script when command logic needs to manage placement.
