# Pushbutton template guidance

## Before editing

- Read the [repository instructions](../../../../AGENTS.md) and the adjacent
  [SPEC](SPEC.md) for the behavior and constraints of this bundle.

## Copy and adapt

- Copy to a named `.pushbutton` folder under a supported ribbon parent. If
  the parent declares `layout`, use the exact folder stem in that list.
- Replace `[Subtitle]` placeholders with descriptive labels. Import only what
  the command uses. [Python script guide](../../../../docs/knowledge/python-pyrevit.md#script-layout)
- Keep the script title, bundle title, and tool version in sync. Replace the
  sample authors, workflow, and updates in the YAML, and record the copied
  command’s identity and Git evidence in its SPEC.
  [Metadata rules](../../../../docs.ai/TOOL_VERSIONING.md#script-and-bundle-ownership)
- Adapt [help.html](help.html) for local help. Activate `help_url` for a real
  web help page. Use the [config-enabled starter](../template.config.pushbutton/README.md)
  when the command needs a separate Shift-click action.

## Verify

- Run the checks in the [SPEC’s validation section](SPEC.md#validation).
  Record the results and any live Revit checks still pending.
