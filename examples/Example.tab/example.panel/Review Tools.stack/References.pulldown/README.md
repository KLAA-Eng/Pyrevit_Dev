# References

## What it is

A `.pulldown` that gives an external guide and a bundled Revit family a
shared ribbon menu.

## Revit behavior

Open References, then choose Open pyRevit Guide to launch the documentation
in the default browser or Place Lumber Family to start placing structural
framing in a compatible project view.

## Bundle structure

| Entry | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the menu label and entry order. |
| [Open pyRevit Guide.urlbutton](Open%20pyRevit%20Guide.urlbutton/README.md) | Opens the pyRevit 7.0 extension reference. |
| [Place Lumber Family.content](Place%20Lumber%20Family.content/README.md) | Loads and places the supplied lumber family. |
| [SPEC.md](SPEC.md) | Defines parent placement and menu behavior. |
| [AGENTS.md](AGENTS.md) | Gives guidance for adapting the pulldown. |

[Pulldown starter](../../../../_Templates/UI/template.pulldown/README.md)
