# Legacy invoke DLL example guidance

## Before editing

- Read the [repository instructions](../../../../AGENTS.md) and the adjacent
  [SPEC](SPEC.md).

## Copy and adapt

- Use a supported `.invokebutton` folder for a runnable copy. Preserve the legacy binary and use the [invoke button template](../Name.invokebutton/README.md) for new work.
- Confirm the assembly and fully qualified command type against the target Revit API before running a copy. Choose `context` based on the invoked command’s document requirements.
- Follow the [metadata rules](../../../../docs.ai/TOOL_VERSIONING.md#script-and-bundle-ownership)
  for the copied command’s title, tooltip, and version evidence.

## Verify

- Run the checks in [SPEC.md](SPEC.md#validation) and record the target
  Revit and pyRevit versions alongside live results.
