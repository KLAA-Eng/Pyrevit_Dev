# Tab Template

## What it is

A `.tab` bundle creates a named tab on the Revit ribbon. It groups panels for
a discipline, project workflow, or set of related tools.

## Revit behavior

pyRevit uses `title` as the displayed tab name and `layout` to order its
panels. A tab needs at least one populated panel to try it in Revit. The
starter leaves `layout` empty until you add panels.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the tab caption and panel order. A commented example shows how to list two panels. |
| [SPEC.md](SPEC.md) | Describes placement, inputs, and how to verify the bundle. |
| [AGENTS.md](AGENTS.md) | Gives coding agents instructions for adapting the bundle. |

## Related templates

- [Panel template](../template.panel/README.md) shows where commands go inside a tab.
- [Example tab](../../../Example.tab/README.md) shows the tab and panel folder structure.
