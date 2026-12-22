# Panel Template

## What it is

Use a `.panel` bundle to group related tools on a Revit ribbon tab.
For example, a Sheet Tools panel can put commands for renumbering,
exporting, and reviewing sheets in one place.

## Revit behavior

When pyRevit loads the extension, `title` supplies the panel caption.
`layout` sets the order of its commands and groups. In the example
layout, `---` adds a separator and entries below `">>>"` appear in
the panel’s slide-out. [pyRevit layout guide](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/layout/)

The starter includes optional examples for panel background colors and
for starting the panel collapsed. A collapsed panel expands on hover.
[pyRevit panel options](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/ui-bundles/#panel-ui-bundle)

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the panel caption and tool order. Includes a Sheet Tools example with optional appearance settings. |
| [SPEC.md](SPEC.md) | Describes where the panel belongs, what it can contain, and how to verify it. |
| [AGENTS.md](AGENTS.md) | Gives coding agents instructions for adapting the starter. |

## Copy and try it in Revit

1. Copy `template.panel` directly into a `.tab` folder. Rename the copy
   to something like `Sheet Tools.panel`.
2. Set `title` to the caption you want users to see, such as `Sheet Tools`.
3. Add at least one command to the panel. In `layout`, list the exact child
   folder names without their bundle suffixes. For example,
   `Renumber.pushbutton` uses the entry `Renumber`.
4. Add the panel’s folder name without `.panel` to the parent tab’s
   `layout`. For `Sheet Tools.panel`, use `Sheet Tools`.
5. Load the extension in Revit. Find the panel on its parent tab and
   confirm the tools appear in the order you set. If you added a slide-out,
   expand it to verify the tools listed there.

## Related templates

- [Tab template](../template.tab/README.md) shows where to place the panel.
- [Pushbutton template](../../Commands/_Template.pushbutton/README.md) adds
  a command to the panel.
- [Panel button template](../../Commands/Name.panelbutton/README.md) adds
  a settings launcher in the panel’s corner.
