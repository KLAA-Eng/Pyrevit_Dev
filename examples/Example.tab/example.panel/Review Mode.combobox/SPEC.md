# Review Mode contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab/example.panel/Review Mode.combobox` |
| Tool ID | `example-review-mode` |
| Path aliases | `examples/Example.tab/example.panel/Review Mode.combobox`, `bundles/Example.tab/example.panel/Review Mode.combobox` |
| Version inputs | `bundle.yaml`, `script.py` |
| Maturity | Copyable training example |
| Tool version | `v0.0` |
| Status/origin | Unreleased example based on the combo box starter |
| pyRevit profile | C# ribbon loader, 7.0 baseline |
| Revit versions live-tested | Pending |

## Behavior and scope

Place this control directly under a panel. Revit selects the first valid
member, **Quick Review**, when the control is created. The callback stores the
new member ID under `ctx.user_data["review_mode"]`. The state belongs to the
control and is held in memory. Other commands in the panel use their own
inputs and settings.

## Bundle contract

| Component | Contract |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Declares `quick` and `detailed` in that order, with a visible label and tooltip for each. |
| [script.py](script.py) | Exports `__cmb_on_change__(sender, args, ctx)` to record `sender.Current.Name` on selection change. A missing current member leaves the stored state intact. |

The [combo box starter SPEC](../../../_Templates/Ribbon%20Controls/template.combobox/SPEC.md)
describes additional member forms and callbacks.
[pyRevit combo box callbacks](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#script-integration)

## Validation

### Automated checks

- Validate the script and bundle metadata with the bundle training checks.
- Exercise the callback with both member IDs and with no current member.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Build the control in a supported host. | Quick Review is initially selected and both members appear in order. |
| Select Detailed Review, then Quick Review. | The ribbon shows the selected item each time. |

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.22.2026 | Added the Review Mode example. | Based on starter commit `c065a42`. |
