# Copying the panel starter

- Follow the [repository instructions](../../../../AGENTS.md) and read
  [SPEC.md](SPEC.md). Copy this folder under a named `.tab`, preserve the
  `.panel` suffix, and replace the placeholder stem and YAML title.
- Add commands, pulldowns, split buttons, split-push buttons, or stacks using
  the placement rules in the [catalog](../../README.md). Give the panel at most
  one direct `.panelbutton` when it needs a configuration launcher.
- Match each layout entry to the exact stem of a real direct child. Update the
  parent tab's YAML when the panel is ready and keep the document trio current.
- From the repository root, run
  `python -m unittest discover -s tests -p bundle_training_test.py`. Parse the
  YAML and check the child names against the layout. Model effects belong to
  the child commands and must be documented there.
