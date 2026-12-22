# Copying the split button starter

- Follow the [repository instructions](../../../../AGENTS.md) and use the
  [technical contract](SPEC.md). Rename the stem and YAML title. Keep the
  `.splitbutton` suffix and list the copied bundle in its parent's layout
  where a layout is used.
- Place the copied bundle in a panel or a compatible stack. Replace placeholder layout names with exact case-sensitive stems of eligible direct children.
- Check the child names and first position. Verify the change of primary action in a later host trial.
- Run `python -m unittest discover -s tests -p bundle_training_test.py`
  from the repository root.
