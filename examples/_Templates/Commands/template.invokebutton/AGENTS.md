# Invoke button template guidance

## Before editing

- Read the [repository instructions](../../../../AGENTS.md) and [SPEC](SPEC.md).

## Copy and adapt

- Keep the `.invokebutton` suffix. Use the folder stem in the parent’s `layout`
  when present.
- Build the supplied [source project](source/TrainingCommands.csproj) against
  the target Revit API. Stage the compatible DLL in `bin/` and update the
  bundle’s Revit version bounds for the rebuilt assembly.
- Set the fully qualified `IExternalCommand` name in `command_class`.
- Replace the sample title, metadata, and SPEC identity. Use the
  [metadata rules](../../../../docs.ai/TOOL_VERSIONING.md#script-and-bundle-ownership).

## Verify

- Run the [SPEC checks](SPEC.md#validation) and record the results and any
  pending Revit checks.
