# Checkbox template guidance

## Before editing

- Read the [repository instructions](../../../../AGENTS.md) and the
  [checkbox contract](SPEC.md). Use pyRevit 7.2.0 or later for host checks.

## Copy and adapt

- Keep the `.checkbox` suffix. Place the copy in a panel or a checkbox-only
  stack. Where a parent uses `layout`, list the exact folder stem.
- Match the title and tool version across the script, YAML, and SPEC.
  Keep startup and toggle behavior in the documented callback signatures.
  [Repository metadata rules](../../../../docs.ai/TOOL_VERSIONING.md#script-and-bundle-ownership)
- Set the starting state in `checked`. If a copy needs saved settings,
  restore them in `__chk_init__` and persist them explicitly in the change
  callback. Reserve the callbacks for work outside Revit transactions.

## Verify

- Run the [SPEC validation checks](SPEC.md#validation). Record the engine
  checks, exact host versions, and pending live scenarios.
