# Panel template guidance

## Before editing

- Read the [repository instructions](../../../../AGENTS.md), the adjacent
  [SPEC](SPEC.md), and the [starter catalog](../../README.md) for bundle placement.

## Copy and adapt

- Copy the bundle under a `.tab`, preserve `.panel`, and set the displayed
  caption. Add the exact panel stem to the parent’s `layout` when it uses one.
- Add eligible children and order their exact stems in the panel’s `layout`.
  Use `---` for a separator and quote `">>>"` to start the slide-out.
- Use one direct `.panelbutton` if the panel needs a corner settings launcher.
  Leave appearance settings commented unless the copy needs an override.

## Verify

- Run the checks in the [SPEC’s validation section](SPEC.md#validation).
  Record the results and any live Revit checks still pending.
