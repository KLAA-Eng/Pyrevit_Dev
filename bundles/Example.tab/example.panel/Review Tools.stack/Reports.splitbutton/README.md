# Reports

## What it is

A `.splitbutton` that groups two project reports and lets the user repeat the
last report from the main button.

## Revit behavior

With a project open, Wall Report is the first primary action and groups wall
instances by type. Selecting Sheet Report from the menu lists
non-placeholder sheets and makes Sheet Report the primary action. Select
Wall Report from the menu to switch back.

## Bundle structure

| Entry | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the group label and places the initial report first. |
| [Wall Report.pushbutton](Wall%20Report.pushbutton/README.md) | Counts walls by type. |
| [Sheet Report.pushbutton](Sheet%20Report.pushbutton/README.md) | Lists project sheets. |
| [SPEC.md](SPEC.md) | Defines the split-button behavior and verification. |
| [AGENTS.md](AGENTS.md) | Gives guidance for adapting the report group. |

[Split-button starter](../../../../_Templates/UI/template.splitbutton/README.md)
