# Checkbox Template

## What it is

A pyRevit checkbox is a ribbon control for an on/off option. This starter
shows how to set its starting value and update the label when it changes.

## Revit behavior

On pyRevit 7.2.0 or later, copy the bundle directly under a panel or into a
stack made up of checkboxes. In this starter the checkbox starts unchecked
with the label `Disabled`. Checking it changes the label to `Enabled`.
The toggle affects ribbon state for the current load. A reload starts from
the YAML default.

## Bundle structure

| File | Purpose |
| --- | --- |
| [script.py](script.py) | Shows the current checked state at ribbon load and after a toggle. |
| [bundle.yaml](bundle.yaml) | Holds the title, tooltip, author, and starting state. The `checked` value accepts `true` or `false`. |
| [SPEC.md](SPEC.md) | Describes callback behavior, state options, and verification. |
| [AGENTS.md](AGENTS.md) | Gives agents instructions for adapting the bundle. |

## Related templates

- [Combo box template](../template.combobox/README.md) lets users choose from a list.
- [Pushbutton with settings](../../Commands/template.config.pushbutton/README.md) uses a separate Shift-click action.

[pyRevit ribbon bundle reference](https://docs.pyrevitlabs.io/latest/extensions/#bundle-structure)
