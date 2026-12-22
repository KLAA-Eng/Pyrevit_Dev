# Show Details contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab/example.panel/Show Details.checkbox` |
| Tool ID | `example-show-details` |
| Path aliases | `examples/Example.tab/example.panel/Show Details.checkbox`, `bundles/Example.tab/example.panel/Show Details.checkbox` |
| Version inputs | `bundle.yaml`, `script.py` |
| Maturity | Copyable training example |
| Tool version | `v0.0` |
| Status/origin | Unreleased example based on the checkbox starter |
| pyRevit profile | pyRevit 7.2.0 or later |
| Revit versions live-tested | Pending |

## Behavior and scope

The checkbox belongs directly to the Example panel. It loads unchecked and
sets its label to `Show Details (Off)`. A click updates the label from the
current checked state. Reload restores the YAML default. The callbacks
change only the ribbon label and run outside Revit API context.

## Bundle contract

| Component | Contract |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Declares a Boolean `checked: false` to initialize the checkbox. |
| [script.py](script.py) | Exports `__chk_init__(ctx)` and `__chk_on_change__(sender, args, ctx)`. Both derive `ctx.text` from `ctx.is_checked`. |

The [checkbox starter SPEC](../../../_Templates/Ribbon%20Controls/template.checkbox/SPEC.md)
describes compatible stacks and callback options.
[pyRevit checkbox callbacks](https://docs.pyrevitlabs.io/latest/extensions/#bundle-structure)

## Validation

### Automated checks

- Validate the script and bundle metadata with the bundle training checks.
- Exercise the init and change callbacks for checked and unchecked state.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Build the checkbox on pyRevit 7.2.0 or later. | The initial label is Show Details (Off). |
| Check, uncheck, and check it again. | The label follows the checkbox on every click. |
| Reload the ribbon while checked. | The checkbox starts unchecked with Show Details (Off). |

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added the Show Details example. | Based on starter commit `a2d9473`. |
