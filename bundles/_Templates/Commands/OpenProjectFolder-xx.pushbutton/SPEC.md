# Link Project Folder contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `bundles/_Templates/Commands/OpenProjectFolder-xx.pushbutton` |
| Tool ID | `link-project-folder-reference` |
| Path aliases | `bundles/_Templates/Commands/OpenProjectFolder-xx.pushbutton`, `bundles/_Templates/OpenProjectFolder-xx.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Tool version | `v0.0` |
| Status/origin | Unreleased refinement of a retained project-folder example. |
| Maintainer | KL&A |
| Revit versions live-tested | Pending |

## Behavior and scope

Open a Revit project with the `Project_Folder_Path` text parameter bound to
Project Information. The first click prompts for a path and saves it. Later
clicks open the saved location and offer to reset or clear it. Canceling the
path prompt preserves the current value.

## Bundle contract

The command requires an active project and a `Project_Folder_Path` parameter of
text storage on Project Information. The script rejects a missing document,
family document, or missing or mismatched parameter.

The initial prompt writes a nonempty value and exits. An existing value is
passed to the Windows shell. The follow-up dialog can reset or clear the value
in a Revit transaction. Canceling leaves the model value intact.

## Validation

Inspect the YAML and the referenced payload before using a copy. Record the
Revit and pyRevit versions and exact scenario for live results.

| Scenario | Expected result |
| --- | --- |
| Missing project or text parameter | The command exits with an explanation. The project is unchanged. |
| First click with a blank parameter | Entering a path writes it. Canceling leaves the parameter empty. |
| Saved path opens or fails | The command offers reset and clear actions. Canceling preserves the current model value. |

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Aligned the project-folder example with the project document context. | `20cf3e6` records the historical template move. The current diff records the updated entry point. |

[Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)