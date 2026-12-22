# Pulldown Template

## What it is

Use a `.pulldown` bundle to put related commands in a single ribbon menu.
For example, a Sheet Actions menu could group a sheet-checking command
with a link to the sheet standards. Place the bundle in a panel or a
compatible stack.

## Revit behavior

Click the pulldown to open its menu, then choose a command. The `title`
sets the label on the ribbon, and `layout` sets the order of the menu
items. Each menu item gets its action from the command bundle inside it.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the ribbon label and menu order. The example entries are placeholders for the commands you add. |
| [SPEC.md](SPEC.md) | Describes where the pulldown belongs and which commands it can contain. |
| [AGENTS.md](AGENTS.md) | Gives coding agents instructions for adapting the starter. |

## Copy and try it in Revit

1. Copy `template.pulldown` into a panel or compatible stack. Rename the
   copy to something like `Sheet Actions.pulldown`.
2. Set `title` to the label you want users to see, such as `Sheet Actions`.
3. Add the command bundles inside the pulldown. Replace the example
   `layout` entries with the exact child folder names without their
   suffixes. For example, `Inspect Sheets.pushbutton` and
   `Sheet Guide.urlbutton` use `Inspect Sheets` and `Sheet Guide`.
4. If the parent has a `layout` list, add the pulldown’s folder name
   without `.pulldown`. For this example, use `Sheet Actions`.
5. Load the extension in Revit, open the menu, and check that the
   commands appear in the order you set. Try a menu item to verify its
   command runs.

## Related templates

- [Panel template](../template.panel/README.md) shows how to place a
  pulldown on a ribbon panel.
- [Stack template](../template.stack/README.md) shows where a pulldown
  can sit alongside other controls.
- [Pushbutton template](../../Commands/_Template.pushbutton/README.md)
  provides a command to put in the menu.
