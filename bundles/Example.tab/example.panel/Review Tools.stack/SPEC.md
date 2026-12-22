# Review Tools stack contract

## Identity

| Field | Value |
| --- | --- |
| Bundle type | `.stack` |
| Parent | `example.panel` or another compatible panel |
| pyRevit reference profile | 7.0.0.26278 baseline |
| Live Revit verification | Pending |

## Bundle contract

The parent panel's `layout` refers to the stack by its stem, `Review Tools`.
The stack's own `layout` takes the stems of its immediate children in this
order.

1. `Review Toggle` is a smartbutton.
2. `References` is a pulldown with two actions.
3. `Reports` is a split button with two actions.

Each group occupies one of the three stack positions. pyRevit renders the
stack without a separate group caption. The supported stack size and eligible
bundle types are documented in the
[stack starter contract](../../../_Templates/UI/template.stack/SPEC.md).

## Validation

- Run `python -m unittest discover -s tests -p bundle_training_test.py` from the
  repository root to verify layout and containment.
- In a compatible Revit and pyRevit host, copy the stack under a panel and
  confirm that all three compact controls render in order and their actions
  can be reached. Record the host versions and results.
