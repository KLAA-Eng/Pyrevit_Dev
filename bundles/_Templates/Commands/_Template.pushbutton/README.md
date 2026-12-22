# Pushbutton Template

A copyable pyRevit pushbutton with an example tooltip and local help page.
In the starter, clicking the button prints the Alt-click shortcut for
opening the source folder.

## Copy the starter

1. Copy `_Template.pushbutton` to a panel or compatible stack or command group
   in your UI extension. Give it a discoverable name such as
   `Review Status.pushbutton` and add `Review Status` to the parent's
   `layout` if the parent uses one.
2. Set the command title and version in [script.py](script.py). Add the matching
   title, tooltip, attribution, and availability in [bundle.yaml](bundle.yaml).
   Replace the fictional workflow and authors in the metadata and the example
   content in [help.html](help.html).
3. Fill in the copied [SPEC.md](SPEC.md) with the real command contract and
   version evidence. Use an active Revit document and select an element to try
   the starter before adapting it.

## Script format

Start with the UTF-8 declaration, any required future imports, and the title
and version assignments. Give each divider a plain-text label between its
equals-sign and hyphen lines. Replace the starter's `[Subtitle]` placeholders
with labels that describe what the code does. Import only the modules the
command uses. See the [script layout](../../../../docs/knowledge/python-pyrevit.md#script-layout)
and [divider format](../../../../docs/knowledge/python-comments.md#ascii-art-section-dividers).

## Bundle format

Keep the tooltip, author attribution, and help URL in `bundle.yaml`. Use
numbered steps in `How-to` and show the three most recent updates in
`Last Updates`, newest first. The starter illustrates the format with a
fictional workflow and three fictional updates. For a new command, use the
updates that have evidence in its own SPEC. Choose one of the `context`
forms shown in the YAML comments to control when the button is available.
[Repository metadata rules](../../../../docs.ai/TOOL_VERSIONING.md#script-and-bundle-ownership)

For a command with a separate settings action, use the
[config-enabled starter](../config.pushbutton/README.md).
