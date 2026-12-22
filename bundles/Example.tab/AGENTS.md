# Example tab guidance

- Follow the [repository instructions](../../AGENTS.md) and the
  [tab specification](SPEC.md).
- Keep `example.panel` as the sole direct panel. Use the exact folder stem
  `example` in [bundle.yaml](bundle.yaml).
- Use the [starter catalog](../_Templates/README.md) for work on individual
  templates. The example tab is a reference folder for future template
  placement and requires no Revit setup.
- Run `python -m unittest discover -s tests -p bundle_training_test.py` from
  the repository root after changing this layout.
