# Add-in Commands contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab/example.panel/Add-in Commands.splitpushbutton` |
| Bundle type | `.splitpushbutton` |
| Placement | Direct child of `example.panel`. |
| pyRevit reference profile | Installed pyRevit 7.0.0.26278. |
| Revit host | Revit 2024 for the included command assembly. |
| Live Revit verification | Pending |

## Behavior and scope

[bundle.yaml](bundle.yaml) orders the immediate children by their exact
folder stems. The first child supplies the fixed main action.
Selecting the link from the menu runs it once. The main action stays
on Run Bundled Command.

Both children invoke the same read-only command. The
[link contract](Run%20Loaded%20Command.linkbutton/SPEC.md) explains when pyRevit
can create the second button and how to load its dependency.

[pyRevit 7.0 split-button builder](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitAssemblyBuilder/UIManager/Buttons/SplitButtonBuilder.cs#L184-L245)

## Validation

### Automated checks

- Run `python -m unittest discover -s tests -p bundle_training_test.py`.
- Confirm the layout resolves to the invoke and link children in that order
  and both target the same command class.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Start Revit 2024 without preloading the companion assembly. | The main area runs the bundled command. |
| Load the companion through Revit and reload pyRevit in the same session before running the invoke example. | Run Loaded Command is available from the menu. |
| Choose Run Loaded Command, close its dialog, then click the main area. | Both actions open their confirmation dialog. Run Bundled Command stays primary. |
| Build the training ribbon on another Revit version. | pyRevit filters both Revit 2024 children from the group. |

Record the Revit and pyRevit versions with live results.
