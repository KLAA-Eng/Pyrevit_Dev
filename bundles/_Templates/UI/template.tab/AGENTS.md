# Tab template guidance

## Before editing

- Read the [repository instructions](../../../../AGENTS.md), the adjacent
  [SPEC](SPEC.md), and the [starter catalog](../../README.md) for bundle placement.

## Copy and adapt

- Copy the bundle to the UI extension root and give it a discoverable `.tab`
  name. Set the displayed caption in `bundle.yaml`.
- Add named `.panel` children and list their exact folder stems, without
  `.panel`, in `layout`. Keep `layout: []` while the template is empty.

## Verify

- Run the checks in the [SPEC’s validation section](SPEC.md#validation).
  Record the results and any live Revit checks still pending.
