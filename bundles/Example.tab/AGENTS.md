# Drawing Review Lab guidance

- Follow the [repository instructions](../../AGENTS.md) and use the
  [tab contract](SPEC.md) for the loader and verification rules. Compare new
  bundles with the [starter catalog](../_Templates/README.md) before registering
  them in the lab.
- Keep the tab path `Example.tab` and the YAML title `Drawing Review Lab`.
  Add complete named `.panel` folders directly under this tab. Use the exact
  panel stem as the entry in [bundle.yaml](bundle.yaml).
- The tab registers [Review.panel](Review.panel/AGENTS.md). That panel owns
  the `Sheet Summary` entry. Update the human index when a target exists so
  each new local link resolves.
- Preserve the legacy `.panel` tree and its assets until their disposition is
  documented. Keep legacy paths out of the teaching layout. The layout controls
  order and does not filter unlisted children on the 7.0 C# loader.
- Run `python -m unittest discover -s tests -p bundle_training_test.py` from
  the repository root after editing the metadata. Follow the
  [verification commands](../../docs/plans/pyrevit-bundle-training-tasks.md#verification-commands)
  for this checkpoint.
