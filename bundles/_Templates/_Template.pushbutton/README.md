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

If your copied button needs settings or an alternate action, add `config.py`
beside `script.py`. pyRevit uses `config.py` on Shift-click when present and
falls back to `script.py` otherwise. Describe the copied button's Shift-click
behavior in its tooltip and SPEC. [pyRevit click modes](https://docs.pyrevitlabs.io/latest/build-extensions/scripting/click-modes/#shift-click-config-or-alternative-mode)

See the [technical contract](SPEC.md) and [starter catalog](../README.md).
