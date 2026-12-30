# Run Dynamo Graph contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab/example.panel/Run Dynamo Graph.pushbutton` |
| Tool ID | `example-run-dynamo-graph` |
| Path aliases | `examples/Example.tab/example.panel/Run Dynamo Graph.pushbutton`, `bundles/Example.tab/example.panel/Run Dynamo Graph.pushbutton` |
| Version inputs | `bundle.yaml`, `script.dyn` |
| Tool version | `v0.0` |
| Status/origin | Unreleased training example using the [Dynamo pushbutton starter](../../../_Templates/Commands/template.dyn.pushbutton/README.md) format and artwork. |
| Maintainer | Example Tools |
| pyRevit reference profile | Installed pyRevit 7.0.0.26278. |
| Dynamo reference profile | Dynamo for Revit 2.19.3 in Revit 2024. |
| Revit versions live-tested | Pending |

## Behavior and scope

[script.dyn](script.dyn) sends the result of the Code Block expression
`20 + 22;` to the Watch node. The graph runs in Automatic mode and has no
external packages, Python nodes, or Revit model writes.

## Bundle contract

| Component | Contract |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Uses `doc-project` to require an active Revit project. `engine.clean: true` requests a clean Dynamo model and `engine.automate: false` allows the normal UI execution path. |
| [script.dyn](script.dyn) | Dynamo graph entry point. Both nodes come from the installed Dynamo core libraries. |
| Click behavior | Normal click runs the graph without opening the Dynamo window when it starts closed. On the pyRevit 7.0 reference profile, Ctrl-click sets debug mode, which asks Dynamo to show its window. |

[pyRevit Dynamo command documentation](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/command-bundles/#dynamobim-scripts) · [pyRevit 7.0 command dispatch](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLabs.PyRevit.Runtime/ScriptCommands.cs) · [pyRevit 7.0 Dynamo execution options](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLabs.PyRevit.Runtime/DynamoBIMEngine.cs#L79-L90)

## Validation

### Automated checks

- Validate the metadata with `scripts.check_tool_metadata.validate_bundle`.
- Parse `script.dyn` as JSON and verify the connector joins the Code Block
  output to the Watch input and that all node and port IDs are unique.
- Run `python -m unittest discover -s tests -p bundle_training_test.py`.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Click Run Dynamo Graph with an open project and Dynamo closed. | pyRevit launches the graph in the background and the project is unchanged. |
| Ctrl-click Run Dynamo Graph. | Dynamo opens the graph and shows `42` in the Watch node. |

Record the Revit, pyRevit, and Dynamo versions with live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added a two-node Dynamo example for running a graph from the ribbon. | Pending Git record for this example. |

[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)
