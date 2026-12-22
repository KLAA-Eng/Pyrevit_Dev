# Split-push Button Template

## What it is

A `.splitpushbutton` bundle pairs a fixed primary ribbon action with a menu of
related commands. Use it when one action should stay in the main position.

## Revit behavior

On the pyRevit 7.0 baseline, clicking the primary area runs the first child.
Choosing another command from the menu runs that command once and the first
child remains primary.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the label and lists commands in order. The first listed command supplies the fixed primary action. |
| `icon.png` and `icon.dark.png` | Optional ribbon artwork for the group. |
| [SPEC.md](SPEC.md) | Describes placement, inputs, and how to verify the bundle. |
| [AGENTS.md](AGENTS.md) | Gives coding agents instructions for adapting the bundle. |

## Ribbon icons

Add matching icons if the group needs custom ribbon artwork. pyRevit uses
`icon.png` on the light ribbon and `icon.dark.png` on the dark ribbon. If
only `icon.png` is supplied, pyRevit uses it in both themes.
[KLCode ribbon icon library](../../../../lib/_icons/ribbon/) · [pyRevit ribbon icon documentation](https://docs.pyrevitlabs.io/7.0/theming/#ribbon-icons)

## Related templates

- [Split button template](../template.splitbutton/README.md) can use the last chosen command as the primary action.
- [Pushbutton template](../../Commands/_Template.pushbutton/README.md) adds an action to the group.
