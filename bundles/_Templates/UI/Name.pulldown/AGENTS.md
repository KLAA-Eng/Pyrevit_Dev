# Copying the pulldown starter

- Follow the [repository instructions](../../../../AGENTS.md) and use the
  [technical contract](SPEC.md). Rename the stem and YAML title. Keep the
  `.pulldown` suffix and list the copied bundle in its parent's layout
  where a layout is used.
- Place the copied bundle in a panel or a compatible stack. Replace placeholder layout names with exact case-sensitive stems of eligible direct children.
- Check that the copy's layout resolves to immediate supported command children in the intended order.
- Run `python -m unittest discover -s tests -p bundle_training_test.py`
  from the repository root.
