# Split Button Template

## What it is

A `.splitbutton` bundle combines a primary ribbon action with a menu of
related commands. Use it when the last command chosen from the menu should be
easy to repeat.

## Revit behavior

On the pyRevit 7.0 baseline, the first available child starts as the primary
action. Choosing another command from the menu runs it and makes it primary
for the next click.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the label and lists commands in order. The first available listed command starts as the primary action. |
| `icon.png` and `icon.dark.png` | Optional ribbon artwork for the group. |
| [SPEC.md](SPEC.md) | Describes placement, inputs, and how to verify the bundle. |
| [AGENTS.md](AGENTS.md) | Gives coding agents instructions for adapting the bundle. |

## Ribbon icons

Add matching icons if the group needs custom ribbon artwork. pyRevit uses
`icon.png` on the light ribbon and `icon.dark.png` on the dark ribbon. If
only `icon.png` is supplied, pyRevit uses it in both themes.
[KLCode ribbon icon library](../../../../lib/_icons/ribbon/) · [pyRevit ribbon icon documentation](https://docs.pyrevitlabs.io/7.0/theming/#ribbon-icons)

## Related templates

- [Split-push button template](../template.splitpushbutton/README.md) keeps the first command primary.
- [Pushbutton template](../../Commands/_Template.pushbutton/README.md) adds an action to the group.
