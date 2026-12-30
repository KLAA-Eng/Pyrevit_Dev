# Link button starter contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/Commands/template.linkbutton` |
| Tool ID | `replace-with-stable-link-id` |
| Path aliases | `examples/_Templates/Commands/template.linkbutton`, `bundles/_Templates/Commands/template.linkbutton`, `bundles/_Templates/Commands/Name.linkbutton`, `bundles/_Templates/Name.linkbutton` |
| Version inputs | `bundle.yaml` |
| Tool version | `v0.0` |
| Status/origin | Unreleased. Original generic training starter. |
| Maintainer | KL&A |
| pyRevit reference profile | 7.0.0.26278 baseline |
| Revit versions live-tested | Pending |

## Behavior and scope

The ribbon builder binds the command from an already-loaded add-in. The
external add-in owns the command's effects and cancellation. If the target
assembly is missing when the ribbon is built, pyRevit cannot bind it.

## Bundle contract

Use a named copy under an eligible panel, stack, or command group. Set the
tooltip version to the tool version recorded below.

| Component | Contract |
| --- | --- |
| `assembly` and `command_class` | Identify the loaded assembly and its fully qualified `IExternalCommand` class. |
| `availability_class` | Optional fully qualified `IExternalCommandAvailability` implementation in the same assembly. |
| Availability | Use the target add-in's availability handler when it needs custom rules. |

[pyRevit bundle documentation](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#link-button-bundle)

## Validation

### Automated checks

- Parse `bundle.yaml` and run `scripts.check_tool_metadata.validate_bundle`
  against the starter from the repository root.
- Check the target assembly identifier, the command type name, and any
  configured availability class.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Start Revit with the companion add-in loaded before ribbon creation. | The button invokes the configured command. |
| Open a context covered by the optional handler. | Availability follows the add-in's rules. |

Record the Revit and pyRevit versions with the live results.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Added the generic link button starter. | `a2d9473` added the starter. `9757158` records its move. |
