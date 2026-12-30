# Review Tools

## What it is

A `.stack` bundle that packs three review controls into one ribbon column.

## Revit behavior

In a compatible panel, pyRevit displays Review Toggle, References, and Reports
from top to bottom. The child controls supply the labels and actions.

## Bundle structure

| Entry | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Orders the three immediate child controls. |
| [Review Toggle.smartbutton](Review%20Toggle.smartbutton/README.md) | Switches the button's state and icon. |
| [References.pulldown](References.pulldown/README.md) | Opens a menu for documentation and bundled content. |
| [Reports.splitbutton](Reports.splitbutton/README.md) | Runs the active report and offers the other report in its menu. |
| [SPEC.md](SPEC.md) | Defines placement and verification. |
| [AGENTS.md](AGENTS.md) | Gives guidance for adapting the stack. |

[Stack starter](../../../_Templates/UI/template.stack/README.md)
