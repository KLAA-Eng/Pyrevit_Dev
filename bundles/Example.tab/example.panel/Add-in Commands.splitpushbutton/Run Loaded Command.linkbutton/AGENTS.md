# Run Loaded Command guidance

## Before editing

- Read the [group guidance](../AGENTS.md) and [SPEC](SPEC.md).

## Copy and adapt

- Preserve the `.linkbutton` suffix and use its exact folder stem in the
  parent `layout` when present.
- Keep the assembly name, fully qualified class, and Revit version bounds
  aligned with the [invoke sibling](../Run%20Bundled%20Command.invokebutton/SPEC.md).
  Update the [sample manifest](README.md#prepare-the-revit-2024-example)
  if the target changes.
- Follow the [tool metadata rules](../../../../../docs.ai/TOOL_VERSIONING.md).

## Verify

- Run the [SPEC checks](SPEC.md#validation). Check that the setup loads the
  assembly from disk before rebuilding the pyRevit ribbon.
