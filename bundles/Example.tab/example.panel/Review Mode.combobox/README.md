# Review Mode

## What it is

Review Mode is a ribbon dropdown for choosing one of two review modes. It
demonstrates how a combo box associates a stable ID with each visible label.

## Revit behavior

In a supported ribbon panel, a newly created control selects **Quick Review**
first. Choose **Detailed Review** to change the visible selection and record
its ID in the combo box's callback context. The choice belongs to this control
for the current load.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the ribbon label, tooltip, and two ordered members. |
| [script.py](script.py) | Records the selected member ID when the selection changes. |
| [SPEC.md](SPEC.md) | Defines the callback, placement, and verification. |
| [AGENTS.md](AGENTS.md) | Guides edits and reuse. |

## Related templates

- [Combo box template](../../../_Templates/Ribbon%20Controls/template.combobox/README.md)
- [Show Details checkbox example](../Show%20Details.checkbox/README.md)
