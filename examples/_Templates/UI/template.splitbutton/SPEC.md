# Split Button Template contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/UI/template.splitbutton` |
| Bundle type | `.splitbutton` |
| Placement | Under a `.panel` or a compatible `.stack`. |
| Eligible children | Supported visible command bundles. |
| pyRevit profile | Installed pyRevit 7.0.0.26278 baseline. |
| Live Revit verification | Pending |

## Behavior and scope

On the pyRevit 7.0 baseline, the first available child starts as the primary
action. Choosing another command from the menu runs it and makes it primary
for the next click.

## Bundle contract

- In the 7.0 C# builder, the split button synchronizes its primary action with
  the current child. The first available child is primary initially and
  selecting another menu item updates it.
- The 7.0 C# builder supports pushbuttons, smartbuttons, URL buttons, content
  buttons, invoke buttons, and link buttons. The child owns the selected
  action and its prerequisites.
- The group reads any supplied `icon.png` and `icon.dark.png` for its ribbon
  artwork.

The layout names are examples. Match them to eligible children for a
live trial. See the [README](README.md) for the bundle overview and
[AGENTS.md](AGENTS.md) for adaptation instructions.

[7.0 C# split-button builder](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitAssemblyBuilder/UIManager/Buttons/SplitButtonBuilder.cs#L198-L205) · [pyRevit UI bundle documentation](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/ui-bundles/#split-button-ui-bundle)

## Validation

### Automated checks

- Parse `bundle.yaml` and check that each child entry resolves to an eligible
  immediate bundle in the intended order after adapting the starter.
- Run `python -m unittest discover -s tests -p bundle_training_test.py`
  from the repository root.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Load a split button with two enabled children. | The first child supplies the initial primary action. |
| Choose the second child from the menu, then click the primary area. | The second child runs from the menu and runs again from the primary area. |

Record the Revit and pyRevit versions with live results.
[Training checklist](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-12)
