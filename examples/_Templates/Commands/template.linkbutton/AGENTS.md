# Link button template guidance

## Before editing

- Read the [repository instructions](../../../../AGENTS.md) and [SPEC](SPEC.md).

## Copy and adapt

- Keep the `.linkbutton` suffix. Use the folder stem in the parent’s `layout`
  when present.
- Set the loaded assembly and fully qualified command class. Confirm load
  order.
- Set `availability_class` only if the same assembly supplies that handler.
- Replace the sample title, metadata, and SPEC identity. Use the
  [metadata rules](../../../../docs.ai/TOOL_VERSIONING.md#script-and-bundle-ownership).

## Verify

- Run the [SPEC checks](SPEC.md#validation) and record the results and any
  pending Revit checks.
