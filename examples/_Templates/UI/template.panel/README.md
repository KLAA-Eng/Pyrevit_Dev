# Panel Template

## What it is

A `.panel` bundle creates a group of related tools on a Revit ribbon tab. A
Sheet Tools panel, for example, can collect tools for renumbering, exporting,
and reviewing sheets.

## Revit behavior

The panel caption comes from `title`. The `layout` orders its tools, supports
separators, and can move entries below `">>>"` into a slide-out. Optional
settings control the panel’s colors and whether it starts collapsed.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the panel caption and tool order, with optional examples for color, collapse, separators, and slide-out. |
| [SPEC.md](SPEC.md) | Describes placement, inputs, and how to verify the bundle. |
| [AGENTS.md](AGENTS.md) | Gives coding agents instructions for adapting the bundle. |

## Related templates

- [Tab template](../template.tab/README.md) provides the parent container.
- [Pushbutton template](../../Commands/template.pushbutton/README.md) adds a command to the panel.
- [Panel button template](../../Commands/template.panelbutton/README.md) adds the corner launcher.
