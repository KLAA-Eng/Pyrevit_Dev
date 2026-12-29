# Combo box template guidance

## Before editing

- Read the [repository instructions](../../../../AGENTS.md) and the
  [SPEC](SPEC.md) for placement, member metadata, and callback behavior.

## Copy and adapt

- Copy to a named `.combobox` folder directly under a panel. Use its exact
  stem in the panel’s `layout` when present.
- Choose unique member IDs and put the intended default first. Use the
  [member options](SPEC.md#member-metadata) supported by the target loader.
- Keep the script title, bundle title, and tool version aligned. Keep
  callbacks compatible with `(sender, args, ctx)` and handle an empty current
  item. Update the copy’s identity and evidence in its SPEC.
  [Metadata rules](../../../../docs.ai/TOOL_VERSIONING.md#script-and-bundle-ownership)

## Verify

- Run the checks in [SPEC.md](SPEC.md#validation). Record the pyRevit and
  Revit versions with any live results.
