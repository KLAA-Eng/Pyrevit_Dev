# Run Bundled Command guidance

## Before editing

- Read the [group guidance](../AGENTS.md) and [SPEC](SPEC.md).

## Copy and adapt

- Preserve the `.invokebutton` suffix and the explicit bundle-relative DLL
  path in `bin/Revit2024/`. Use the exact folder stem in the parent
  `layout` when present.
- Rebuild against the target Revit API before changing the version bounds.
  Keep the command class and supported Revit versions aligned with the
  [link sibling](../Run%20Loaded%20Command.linkbutton/SPEC.md).
- Follow the [tool metadata rules](../../../../../docs.ai/TOOL_VERSIONING.md).

## Verify

- Run the [SPEC checks](SPEC.md#validation) for the DLL path, class, build
  target, and Revit version bounds.
