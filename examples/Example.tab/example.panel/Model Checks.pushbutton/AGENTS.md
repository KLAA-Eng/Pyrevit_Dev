# Model Checks guidance

## Before editing

- Read the [repository instructions](../../../../AGENTS.md), the
  [Example tab guidance](../../AGENTS.md), and the [SPEC](SPEC.md).

## Copy and adapt

- Copy the bundle into an eligible ribbon parent. If the parent declares
  `layout`, use the exact folder stem in that list.
- Keep `config.py` beside `script.py` and the setting definition in
  [lib/example_model_check_settings.py](lib/example_model_check_settings.py).
  Preserve saved choices on cancel or empty selection.
- Keep script and bundle titles and versions in sync with local help.
  [Metadata rules](../../../../docs.ai/TOOL_VERSIONING.md#script-and-bundle-ownership)

## Verify

- Run the [SPEC validation checks](SPEC.md#validation). Record the
  results and any live Revit checks still pending.
