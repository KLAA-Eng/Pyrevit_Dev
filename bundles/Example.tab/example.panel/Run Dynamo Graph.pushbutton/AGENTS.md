# Run Dynamo Graph guidance

## Before editing

- Read the [Example panel guidance](../AGENTS.md) and [SPEC](SPEC.md).

## Copy and adapt

- Preserve the `.pushbutton` suffix and the `script.dyn` entry point. Use the
  exact folder stem in the parent's `layout` when present.
- Use built-in Dynamo nodes, keep the graph read-only, and preserve valid
  port connections. Check the saved run mode against the bundle's engine
  settings.
- Follow the [tool metadata rules](../../../../docs.ai/TOOL_VERSIONING.md).

## Verify

- Run the [SPEC checks](SPEC.md#validation). Record the Revit, pyRevit, and
  Dynamo versions for any live results.
