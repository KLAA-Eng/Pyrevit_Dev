# Link Project Folder guidance

## Before editing

- Read the [repository instructions](../../../../AGENTS.md) and the adjacent
  [SPEC](SPEC.md).

## Copy and adapt

- Preserve the `Project_Folder_Path` text parameter contract and cancellation behavior. Apply parameter writes through Revit transactions.
- Verify the host document, the bound parameter, and both the input and external-open paths in a disposable project.
- Follow the [metadata rules](../../../../docs.ai/TOOL_VERSIONING.md#script-and-bundle-ownership)
  for the copied command’s title, tooltip, and version evidence.

## Verify

- Run the checks in [SPEC.md](SPEC.md#validation) and record the target
  Revit and pyRevit versions alongside live results.
