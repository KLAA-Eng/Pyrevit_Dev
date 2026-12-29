# Add-in Commands guidance

## Before editing

- Read the [Example panel guidance](../AGENTS.md), [group SPEC](SPEC.md), and
  the SPEC for each child you change.

## Copy and adapt

- Preserve the `.splitpushbutton` suffix. Use its exact folder stem in the
  parent's `layout` when present. List the two exact child stems in the group
  `layout` with Run Bundled Command first.
- Keep the command class and supported Revit versions aligned between the
  children. Check the [link contract](Run%20Loaded%20Command.linkbutton/SPEC.md)
  before moving the sample DLL.

## Verify

- Run the [SPEC checks](SPEC.md#validation). Confirm that the first child
  supplies the fixed primary action and both children target the same class.
