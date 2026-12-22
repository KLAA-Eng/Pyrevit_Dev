# Tab Template contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/UI/template.tab` |
| Bundle type | `.tab` |
| Placement | Directly under a UI `.extension` root. |
| Eligible children | Named `.panel` folders only. |
| pyRevit profile | Installed pyRevit 7.0.0.26278 baseline. |
| Live Revit verification | Pending |

## Behavior and scope

pyRevit uses `title` as the displayed tab name and `layout` to order its
panels. A tab needs at least one populated panel to try it in Revit. The
starter leaves `layout` empty until you add panels.

## Bundle contract

- `title` sets the ribbon caption. The folder stem identifies the tab
  independently of the caption.
- Each `layout` entry refers to an immediate `.panel` child by its exact stem.
  Use the desired order and populate at least one panel with a runnable
  command for host validation.
- Child commands own their scripts, dependencies, and effects.

The starter has an empty `layout`. Populate it with eligible children for a
live trial. See the [README](README.md) for the bundle overview and
[AGENTS.md](AGENTS.md) for adaptation instructions.

[pyRevit UI bundle documentation](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/ui-bundles/#tab-ui-bundle)

## Validation

### Automated checks

- Parse `bundle.yaml` and check that each child entry resolves to an eligible
  immediate bundle in the intended order after adapting the starter.
- Run `python -m unittest discover -s tests -p bundle_training_test.py`
  from the repository root.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Load a named tab with two populated panels. | The tab caption matches `title`. Both panels appear in the configured order. |
| Run a command from one panel. | Verify the command against its own SPEC. |

Record the Revit and pyRevit versions with live results.
