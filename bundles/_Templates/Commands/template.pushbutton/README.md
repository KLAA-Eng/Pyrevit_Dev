# Pushbutton Template

## What it is

A pyRevit pushbutton is a Revit ribbon button that runs a command when
clicked. A `.pushbutton` bundle keeps the command, its ribbon label and
tooltip, and supporting files together in one folder.

## Revit behavior

This starter is enabled when at least one element is selected. A normal
click prints a reminder in the pyRevit output window. Alt-click opens the
script’s folder in File Explorer. The door review shown in the tooltip
and help page is an example workflow for a future command.

## Bundle structure

<a name="script-format"></a>
<a name="bundle-format"></a>

| File | Purpose |
| --- | --- |
| [script.py](script.py) | Runs the command and defines its title and version. [Python script guide](../../../../docs/knowledge/python-pyrevit.md#script-layout) |
| [bundle.yaml](bundle.yaml) | Sets the ribbon label, tooltip, authors, and when the button is available. [Bundle metadata guide](../../../../docs.ai/TOOL_VERSIONING.md#script-and-bundle-ownership) |
| [help.html](help.html) | Provides local help for the ribbon button. |
| `icon.png` and `icon.dark.png` | Provide light- and dark-theme ribbon artwork. |
| [SPEC.md](SPEC.md) | Describes the command’s behavior and how to verify it. |
| [AGENTS.md](AGENTS.md) | Gives coding agents instructions for working on the bundle. |

## Help

Hover over the button and press F1 to open [help.html](help.html). Set
`help_url` in `bundle.yaml` to open a web help page instead. For a command
without contextual help, omit `help.html` and leave `help_url` unset.

## Ribbon icons

Choose artwork from the [KLCode ribbon icon library](../../../../lib/_icons/ribbon/).
pyRevit uses `icon.png` on the light ribbon and `icon.dark.png` on the dark
ribbon. If you supply only `icon.png`, pyRevit uses it in both themes.
[pyRevit ribbon icon documentation](https://docs.pyrevitlabs.io/7.0/theming/#ribbon-icons)

## Related templates

- [Pushbutton with config.py](../template.config.pushbutton/README.md) provides a separate
  Shift-click settings action.
