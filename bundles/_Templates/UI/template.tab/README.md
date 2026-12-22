# Tab Template

## What it is

Use a `.tab` bundle to give a set of related tools its own tab on the
Revit ribbon. The tab folder sits at the root of a pyRevit extension and
contains the `.panel` folders shown on that tab.

## Revit behavior

When pyRevit loads the extension, `title` supplies the displayed tab
name and `layout` sets the order of its panels. Use the exact panel
folder names without the `.panel` suffix. The starter leaves the layout
empty for you to fill in as you add panels.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the tab name and panel order. Includes an example layout you can adapt. |
| [SPEC.md](SPEC.md) | Describes the bundle’s placement, inputs, and how to verify it. |
| [AGENTS.md](AGENTS.md) | Gives coding agents instructions for adapting the starter. |

## Copy and try it in Revit

1. Copy `template.tab` to the root of your pyRevit extension. Rename the copy
   to something like `Project Review.tab`.
2. Set `title` to the name you want users to see, such as `Project Review`.
3. Add at least one panel containing a command. List the panels in
   `layout` in the order you want them to appear. For example,
   `Overview.panel` and `Reports.panel` use the entries `Overview` and
   `Reports`.
4. Load the extension in Revit. Look for the tab by its displayed name
   and confirm its panels appear in the order you set.

## Related templates

- [Panel template](../template.panel/README.md) shows how to group commands
  inside the tab.
- [Example tab](../../../Example.tab/README.md) shows how a tab and panel
  are arranged on disk.
