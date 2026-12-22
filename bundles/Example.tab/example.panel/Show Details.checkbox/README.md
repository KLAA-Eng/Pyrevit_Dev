# Show Details

## What it is

Show Details is a ribbon checkbox that writes its current on/off state into
its label. It demonstrates how to initialize a checkbox and respond to clicks.

## Revit behavior

On pyRevit 7.2.0 or later, the checkbox starts unchecked and shows
**Show Details (Off)**. Checking it changes its label to **Show Details (On)**.
The setting applies to this control and resets on ribbon reload.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the ribbon label, tooltip, and starting state. |
| [script.py](script.py) | Updates the label at ribbon load and after each click. |
| [SPEC.md](SPEC.md) | Defines the callbacks, placement, and verification. |
| [AGENTS.md](AGENTS.md) | Guides edits and reuse. |

## Related templates

- [Checkbox template](../../../_Templates/Ribbon%20Controls/template.checkbox/README.md)
- [Review Mode combo box example](../Review%20Mode.combobox/README.md)
