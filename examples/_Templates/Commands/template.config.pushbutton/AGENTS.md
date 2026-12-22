# Config-enabled pushbutton guidance

## Before editing

- Read the [repository instructions](../../../../AGENTS.md) and the adjacent
  [SPEC](SPEC.md) for the click and settings behavior.

## Copy and adapt

- Keep `config.py` beside `script.py` and keep the option key shared in
  `lib/model_check_settings.py`. Update the tooltip and help for both actions.
- Save only a confirmed, nonempty selection. Preserve the user’s previous
  choices on cancel.
- Match the title and version across the script, tooltip, and SPEC. Record
  Git evidence for the copied command.
  [Metadata rules](../../../../docs.ai/TOOL_VERSIONING.md#script-and-bundle-ownership)

## Verify

- Run the checks in the [SPEC’s validation section](SPEC.md#validation).
  Record the results and any live Revit checks still pending.
