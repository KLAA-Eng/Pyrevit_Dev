# Review Toggle contract

## Identity

| Field | Value |
| --- | --- |
| Bundle type | `.smartbutton` |
| Tool ID | `example-review-toggle` |
| Path aliases | `examples/Example.tab/example.panel/Review Tools.stack/Review Toggle.smartbutton`, `bundles/Example.tab/example.panel/Review Tools.stack/Review Toggle.smartbutton` |
| Version inputs | `bundle.yaml`, `script.py`, `on.png`, `off.png`, `on.dark.png`, `off.dark.png` |
| Tool version | `v0.0` |
| Status/origin | Unreleased. Adapted from the smartbutton starter. |
| Maintainer | Example Tools |
| pyRevit reference profile | 7.0.0.26278 baseline |
| Parent in this example | `Review Tools.stack` |
| Revit versions live-tested | Pending |

## Behavior and scope

The state starts off in a new Revit session. At ribbon build time,
`__selfinit__(script_cmp, ui_button_cmp, __rvt__)` reads the current state and
sets the passed button's icon before returning `True`. This path can run
without an open document. A normal click reverses the state and updates the
icon. The state belongs to this ribbon demonstration alone.

## Bundle contract

| Component | Contract |
| --- | --- |
| `bundle.yaml` | Matches the title and version in `script.py`. Uses `context: zero-doc` for document-free availability. |
| `script.py` | Stores a Boolean under a namespaced pyRevit session variable. The main guard keeps click behavior separate from startup. |
| `icon.png`, `icon.dark.png` | Show the off glyph until the initializer applies the current state. |
| `on.png`, `off.png` | Supply a KLGreen right-knob icon for on and a KLOrange left-knob icon for off on the light ribbon. |
| `on.dark.png`, `off.dark.png` | Supply KLWhite versions of both state glyphs for the dark ribbon. |

[Smartbutton starter contract](../../../../_Templates/Commands/template.smartbutton/SPEC.md) · [pyRevit script API](https://docs.pyrevitlabs.io/latest/reference/pyrevit/script/#pyrevit.script.toggle_icon)

## Validation

- Run `scripts.check_tool_metadata.validate_bundle` on this directory and
  compile `script.py` with IronPython.
- Exercise startup and successive clicks with host stubs. Verify startup
  displays off when the state is unset, then check the transition to on,
  restoration during initialization, and transition back to off.
- In a compatible host without an open document, verify the knob starts on
  the left, moves right on click, and returns left on the next click in both
  ribbon themes. Check for orange and green on the light ribbon and white on
  dark. Record the Revit and pyRevit versions.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added a ribbon toggle with on and off state icons. | `2a3fee2` records the finished starter used here. This example's first commit is pending. |
