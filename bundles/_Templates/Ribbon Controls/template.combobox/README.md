# Combo box starter

## What it is

A `.combobox` adds a dropdown to the Revit ribbon. It lets someone pick
an option such as a display mode or report type. A script can respond to that
choice or share it with other ribbon actions.

## Revit behavior

Place the control directly under a ribbon panel. A newly created control
starts with **Standard** selected. Choosing **Standard** or **Alternate**
records that option’s ID in the control’s current callback state. The starter
keeps this state in memory.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the ribbon label and tooltip and declares the dropdown members in order. |
| [script.py](script.py) | Records the selected member ID when the selection changes. |
| [SPEC.md](SPEC.md) | Documents the supported member options, callbacks, and checks. |
| [AGENTS.md](AGENTS.md) | Gives instructions for adapting and verifying a copy. |

## Ribbon icons

A copy can supply `icon.png` and an optional `icon.dark.png` for the control.
For an individual option, set its `icon` to the relative path of a 16 × 16
PNG. See the [pyRevit combo box icon guidance](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#icon-specifications).

## Related templates

- [Checkbox](../template.checkbox/README.md) provides a checked or unchecked
  ribbon setting.
- [Default pushbutton](../../Commands/template.pushbutton/README.md)
  runs a command when clicked.
