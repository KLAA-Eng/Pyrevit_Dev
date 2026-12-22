# Example panel contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab/example.panel` |
| Bundle type | `.panel` |
| Placement | Directly under `Example.tab` |
| Profile | Per-bundle prerequisites are listed in the child SPECs |
| Live Revit verification | Pending |

## Behavior and scope

The panel illustrates direct commands, a stack with nested groups, a
split-push group, and direct ribbon controls. The repository copy can be
explored on disk. For host checks, copy only bundles supported by the
target Revit and pyRevit versions.

## Bundle contract

- [bundle.yaml](bundle.yaml) sets the caption and orders controls by their
  exact folder stems. Each group lists its own immediate children.
- `Review Tools.stack` contains three controls. `Add-in Commands.splitpushbutton`
  is a direct panel child. Their SPECs define group behavior and dependencies.
- `Panel Settings.panelbutton` supplies the panel settings launcher.
  `Find Review Tools.nobutton` is a direct panel child outside the visible
  layout. The [archive](../../_archive/_Legacy/) preserves earlier reference files.
- Each child bundle owns its entry point, metadata, and runtime prerequisites.
  See the [folder map](README.md#bundle-structure) for the full hierarchy.

## Validation

### Automated checks

- Run `python -m unittest discover -s tests -p bundle_training_test.py` to
  verify the panel and its groups have complete bundle files and valid layouts.
- Run `python -m unittest discover -s tests -p tool_metadata_test.py` to
  verify command and control metadata.

### Live Revit checks

In a compatible copy, verify the visible order, stack membership, panel
launcher, and Search-only command. Use the child SPECs to select compatible
bundles and verify the individual actions.
