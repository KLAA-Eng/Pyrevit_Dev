# Copying the url button starter

- Follow the [repository instructions](../../../../AGENTS.md) and use the
  [technical contract](SPEC.md). Rename the stem and YAML title. Keep the
  `.urlbutton` suffix and list the copied bundle in its parent's layout
  where a layout is used.
- Place the copied bundle in a panel, a compatible stack, or a command group. Replace the sample `hyperlink` with the intended destination. Keep the bundle script-free.
- Parse YAML, verify the `hyperlink` destination, and confirm the bundle contains no script entry point.
- Run `python -m unittest discover -s tests -p bundle_training_test.py`
  from the repository root.
