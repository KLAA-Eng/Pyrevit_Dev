# Working in examples

Read the [repository guidance](../AGENTS.md) first. Use the
[examples index](README.md) to select the right reference.

- For an existing demo, follow the [Example tab guidance](Example.tab/AGENTS.md)
  and the bundle's adjacent SPEC. Keep demo payloads local and use sample
  identities. The approved layout lives in the [panel guide](Example.tab/example.panel/README.md#bundle-structure).
- For a generic starter, use the [template catalog](_Templates/README.md) for
  placement and required files. Match the conventions of the same bundle type.
- For a snippet, use the [snippet index](_Snippets/README.md) to check its
  source attribution, host context, and model effects.
- For ribbon artwork, follow the [Example tab export conventions](Example.tab/README.md#ribbon-artwork)
  and the [repository icon guide](../docs/DESIGNSYSTEM.md#ribbon-assets).

From the repository root, run the checks relevant to the change. The first
checks placement and catalog links. The second checks script, YAML, and
SPEC metadata.

```powershell
python -m unittest discover -s tests -p bundle_training_test.py
python -m unittest discover -s tests -p tool_metadata_test.py
```
