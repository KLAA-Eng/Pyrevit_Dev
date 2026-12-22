# Panel Template contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/UI/template.panel` |
| Bundle type | `.panel` |
| Placement | Directly under a named `.tab`. |
| Eligible children | Supported direct commands, stacks, pulldowns, split buttons, and split-push buttons. |
| pyRevit profile | Installed pyRevit 7.0.0.26278 baseline. |
| Live Revit verification | Pending |

## Behavior and scope

The panel caption comes from `title`. The `layout` orders its tools, supports
separators, and can move entries below `">>>"` into a slide-out. Optional
settings control the panel’s colors and whether it starts collapsed.

## Bundle contract

- `title` sets the caption. `layout` lists immediate child stems in display
  order. `---` inserts a separator and `">>>"` starts the slide-out.
- `background` and `background_dark` accept one quoted color or a mapping for
  `panel`, `title`, and `slideout`. Missing dark areas use the corresponding
  light colors. `collapsed: true` starts the panel collapsed.
- A direct `.panelbutton` supplies the panel’s configuration launcher. Child
  commands own their runtime behavior and effects.

The starter has an empty `layout`. Populate it with eligible children for a
live trial. See the [README](README.md) for the bundle overview and
[AGENTS.md](AGENTS.md) for adaptation instructions.

[pyRevit UI bundle documentation](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/ui-bundles/#panel-ui-bundle) · [pyRevit layout guide](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/layout/) · [pyRevit panel theme guide](https://docs.pyrevitlabs.io/7.0/theming/#panel-backgrounds)

## Validation

### Automated checks

- Parse `bundle.yaml` and check that each child entry resolves to an eligible
  immediate bundle in the intended order after adapting the starter.
- Run `python -m unittest discover -s tests -p bundle_training_test.py`
  from the repository root.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Load a panel with two visible commands in the listed order. | The panel shows the intended caption and command order. |
| Enable the optional layout or appearance settings. | Verify the separator and slide-out, relevant light and dark colors, and expansion on hover when collapsed. |

Record the Revit and pyRevit versions with live results.
