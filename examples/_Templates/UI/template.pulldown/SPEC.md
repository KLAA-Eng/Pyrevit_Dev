# Pulldown Template contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/UI/template.pulldown` |
| Bundle type | `.pulldown` |
| Placement | Under a `.panel` or a compatible `.stack`. |
| Eligible children | Supported visible command bundles. |
| pyRevit profile | Installed pyRevit 7.0.0.26278 baseline. |
| Live Revit verification | Pending |

## Behavior and scope

Click the pulldown to open the menu, then choose a command. `title` labels the
menu and `layout` orders the entries. The selected child supplies the action.

## Bundle contract

- `title` sets the ribbon label. Match each child’s exact stem in `layout`;
  `---` places a separator between menu entries.
- The 7.0 C# builder supports pushbuttons, smartbuttons, URL buttons, content
  buttons, invoke buttons, and link buttons as children. The child defines the
  prerequisites and effects of its action.
- The group reads any supplied `icon.png` and `icon.dark.png` for its ribbon
  artwork.

The layout names are examples. Match them to eligible children for a
live trial. See the [README](README.md) for the bundle overview and
[AGENTS.md](AGENTS.md) for adaptation instructions.

[7.0 C# pulldown builder](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitAssemblyBuilder/UIManager/Buttons/PulldownButtonBuilder.cs#L229-L298) · [pyRevit UI bundle documentation](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/ui-bundles/#pull-down-ui-bundle)

## Validation

### Automated checks

- Parse `bundle.yaml` and check that each child entry resolves to an eligible
  immediate bundle in the intended order after adapting the starter.
- Run `python -m unittest discover -s tests -p bundle_training_test.py`
  from the repository root.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Load a pulldown with two eligible children. | The menu opens in the configured order. Selecting an entry runs that child. |
| Insert a separator between the children. | A separator appears between the menu entries. |

Record the Revit and pyRevit versions with live results.
[Training checklist](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-10)
