# Pulldown Template

## What it is

A `.pulldown` bundle gives related commands a shared ribbon menu. A Sheet
Actions menu can group a sheet-checking command and a link to the sheet
standards.

## Revit behavior

Click the pulldown to open the menu, then choose a command. `title` labels the
menu and `layout` orders the entries. The selected child supplies the action.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the ribbon label and menu order. The example entries stand in for child commands. |
| `icon.png` and `icon.dark.png` | Optional ribbon artwork for the group. |
| [SPEC.md](SPEC.md) | Describes placement, inputs, and how to verify the bundle. |
| [AGENTS.md](AGENTS.md) | Gives coding agents instructions for adapting the bundle. |

## Ribbon icons

Add matching icons if the group needs custom ribbon artwork. pyRevit uses
`icon.png` on the light ribbon and `icon.dark.png` on the dark ribbon. If
only `icon.png` is supplied, pyRevit uses it in both themes.
[KLCode ribbon icon library](../../../../lib/_icons/ribbon/) · [pyRevit ribbon icon documentation](https://docs.pyrevitlabs.io/7.0/theming/#ribbon-icons)

## Related templates

- [Panel template](../template.panel/README.md) and [stack template](../template.stack/README.md) provide a parent.
- [Pushbutton template](../../Commands/_Template.pushbutton/README.md) adds a menu action.
