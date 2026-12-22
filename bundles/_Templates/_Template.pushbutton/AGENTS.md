# Pushbutton template guidance

- Read the [repository instructions](../../../AGENTS.md), [metadata rules](../../../docs.ai/TOOL_VERSIONING.md#script-and-bundle-ownership),
  and [template contract](SPEC.md). For a new command, copy this bundle to a
  discoverable `.pushbutton` folder and use its exact stem in the parent's
  `layout` when present.
- Keep the copied script's metadata to its literal title and tool version.
  Use explicit imports for the modules the command needs. Fill the
  `[Subtitle]` placeholders with searchable section labels.
- In `bundle.yaml`, keep the matching title, author, and tooltip. Use numbered
  instructions and the three most recent evidenced updates, or all available
  updates when there are fewer. Replace the fictional workflow and authors.
- Keep [config.py](config.py) only for a separate Shift-click action. Update
  its tooltip instructions and preserve the previous preference on cancel.
  Adapt [help.html](help.html) and the example `help_url` to the copied command.
- Replace the starter's SPEC identity and evidence with those of the copied
  command. Run the bundle training and tool metadata tests, compile any
  changed Python with the target IronPython engine, and record live Revit
  evidence for the copied command.
