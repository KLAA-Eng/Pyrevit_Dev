# Pushbutton starter

Use this starter to add a command that runs when someone clicks a ribbon
button. The standard action prints `Pushbutton starter ran.` in the pyRevit
output window. It uses no active Revit document, selection, or custom helper.
The baseline is pyRevit 7.0 with IronPython.

1. Copy `_Template.pushbutton` into a panel or an eligible stack or button
   group in the target UI extension. Choose a discoverable folder name such
   as `Review Status.pushbutton`. Use a stem that starts with neither `.`
   nor `_`. The canonical source stays in the starter catalog outside the
   extension tree.
2. Replace the placeholder identity in [SPEC.md](SPEC.md). Update `__title__`
   and `__version__` in [script.py](script.py), and keep the title, attribution,
   and versioned help current in [bundle.yaml](bundle.yaml). Update the
   parent's `layout` with the exact `Review Status` stem where it uses a
   layout list.
3. In the target Revit session, find the button in the chosen panel or group
   and click it. Confirm the inherited action before replacing it with your
   own command behavior.

Shift-click to open the optional [configuration script](config.py). It shows
the current value of a sample note preference and lets you set it with Yes or
No. Cancel or closing the dialog preserves the value. The normal action
still prints the same starter message. Remove `config.py` from a copy that
only needs the normal action. pyRevit then falls back to `script.py` on
Shift-click. [pyRevit click modes](https://docs.pyrevitlabs.io/latest/build-extensions/scripting/click-modes/#shift-click-config-or-alternative-mode)

## Script format

Start with the UTF-8 declaration, any required future imports, and the two
metadata assignments. Use a three-line divider and a plain-text label for
major sections. Add command setup, helpers, and classes between imports and
`main()` as the action grows. Keep Revit document and selection access inside
the workflow that uses them. End with the guarded call to `main()`. See the
[Python script layout](../../../docs/knowledge/python-pyrevit.md#script-layout)
and [divider format](../../../docs/knowledge/python-comments.md#ascii-art-section-dividers).

See the [technical contract](SPEC.md) and [starter catalog](../README.md).
