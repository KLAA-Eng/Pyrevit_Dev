# Dynamo pushbutton contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/Commands/template.dyn.pushbutton` |
| Tool ID | `dynamo-graph-starter` |
| Path aliases | `examples/_Templates/Commands/template.dyn.pushbutton`, `bundles/_Templates/Commands/template.dyn.pushbutton`, `bundles/_Templates/Commands/dynamo_script-xx.pushbutton`, `bundles/_Templates/dynamo_script-xx.pushbutton` |
| Version inputs | `bundle.yaml`, `script.dyn` |
| Tool version | `v0.0` |
| Status/origin | Unreleased formatting of a retained Dynamo teaching example. |
| Maintainer | KL&A |
| Revit versions live-tested | Pending |

## Behavior and scope

pyRevit passes `script.dyn` to the installed Dynamo for Revit runtime. The
bundled graph is a legacy view-template example recorded in Dynamo 2.2. It
includes archi-lab and embedded Python nodes. Validate those dependencies and
the graph’s effects in a disposable project before using it.

## Bundle contract

The entry point is `script.dyn`. The configured `engine.clean: true` requests a
fresh Dynamo engine. The YAML comments show the optional automation and journal
keys.

The existing graph records Dynamo 2.2.1.5175 and includes archi-lab nodes and
embedded Python. Confirm the installed packages and Python engine against the
target Dynamo version.

## Validation

Inspect the YAML and the referenced payload before using a copy. Record the
Revit and pyRevit versions and exact scenario for live results.

| Scenario | Expected result |
| --- | --- |
| Bundle discovery and launch | A named `.pushbutton` copy passes `script.dyn` to the installed Dynamo runtime. |
| Graph execution | The graph resolves dependencies and has the intended effects in a disposable project. |

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Documented the Dynamo entry point and legacy graph prerequisites. | `20cf3e6` records the historical template move. The current diff records the updated metadata. |

[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)