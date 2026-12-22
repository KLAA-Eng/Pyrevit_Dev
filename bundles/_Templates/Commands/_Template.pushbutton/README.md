# Pushbutton Template

## When to use it

Use this starter to create a pyRevit ribbon button that runs a command when
clicked. The starter prints a reminder that Alt-click opens the source
folder. The door-review walkthrough in the tooltip and help page is a
fictional example you can replace with your own workflow.

## Copy the starter

1. Copy the entire `_Template.pushbutton` folder into a panel or a compatible
   stack or button group in your pyRevit extension.
2. Rename the copy, for example to `Review Status.pushbutton`. If the parent
   lists its children in `layout`, add `Review Status` to that list.
3. Reload pyRevit to load the copied button.

## Try it in Revit

Open a project and select an element. Click the copied button and check the
pyRevit output for the Alt-click reminder. To see the bundled help, hover
over the button and press F1.

## What to customize

<a name="script-format"></a>
<a name="bundle-format"></a>

- [script.py](script.py) is where you write the command action and set its
  title and version. [Python script guide](../../../../docs/knowledge/python-pyrevit.md#script-layout)
- [bundle.yaml](bundle.yaml) sets the ribbon label, tooltip, author, and
  when the button is available. Replace the sample authors, numbered
  instructions, and update entries. [Bundle metadata guide](../../../../docs.ai/TOOL_VERSIONING.md#script-and-bundle-ownership)
- [SPEC.md](SPEC.md) records what the copied command does and how to verify it.

<a name="ribbon-icons"></a>

## Help and ribbon icons

Update [help.html](help.html) with instructions for your command. F1 opens
this local page by default. Set `help_url` in `bundle.yaml` when you have a
web help page.

Replace the cone artwork with icons for your command. pyRevit uses `icon.png`
on the light ribbon and `icon.dark.png` on the dark ribbon. If you supply
only `icon.png`, pyRevit uses it in both themes. [pyRevit ribbon icon documentation](https://docs.pyrevitlabs.io/7.0/theming/#ribbon-icons)

## Related template

Use [Pushbutton with Config](../config.pushbutton/README.md) when your command
needs a separate Shift-click settings action.
