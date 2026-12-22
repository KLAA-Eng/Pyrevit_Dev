# Copying the stack starter

- Follow the [repository instructions](../../../../AGENTS.md) and use the
  [technical contract](SPEC.md). Rename the stem and YAML title. Keep the
  `.stack` suffix and list the copied bundle in its parent's layout
  where a layout is used.
- Place the copied bundle in a panel. Replace placeholder layout names with exact case-sensitive stems of eligible direct children.
- Check that the copy resolves to two or three supported visible controls. A hidden command or a group with no visible actions cannot count towards that total.
- Run `python -m unittest discover -s tests -p bundle_training_test.py`
  from the repository root.
