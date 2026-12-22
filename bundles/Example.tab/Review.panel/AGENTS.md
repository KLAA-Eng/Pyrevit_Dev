# Review panel guidance

- Follow the [Drawing Review Lab guidance](../AGENTS.md) and the
  [panel contract](SPEC.md). Use the
  [generic panel starter](../../_Templates/Name.panel/AGENTS.md) for the copy
  and validation conventions.
- Keep this folder directly under `Example.tab`. The parent layout entry is
  `Review`, matching the folder stem. Keep the YAML display title `Review`.
- Add a layout entry for a command only after its bundle and document trio are
  complete. Use the exact command folder stem without its suffix. The first
  entry, `Sheet Summary`, resolves to [the sheet report](Sheet%20Summary.pushbutton/AGENTS.md).
- Parse both YAML files and confirm each layout entry resolves to an immediate
  child with the correct bundle suffix. Run
  `python -m unittest discover -s tests -p bundle_training_test.py` from the
  repository root.
