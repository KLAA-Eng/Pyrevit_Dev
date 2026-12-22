# Reports split-button contract

## Identity

| Field | Value |
| --- | --- |
| Bundle type | `.splitbutton` |
| Parent | `Review Tools.stack`, a compatible stack, or a panel |
| pyRevit reference profile | 7.0.0.26278 baseline |
| Live Revit verification | Pending |

## Bundle contract

`layout` lists `Wall Report` before `Sheet Report`, using the exact stems of
the two `.pushbutton` children. In a project where both commands are available,
the first starts as the primary action. The 7.0 builder synchronizes the
primary action to the child selected from the menu. The children own the
project context and output.

[Split-button starter contract](../../../../_Templates/UI/template.splitbutton/SPEC.md)

## Validation

- Run `python -m unittest discover -s tests -p bundle_training_test.py` from the
  repository root to verify the two child stems and order.
- In a compatible host, open a project and confirm that the primary area
  initially runs Wall Report. Select Sheet Report from the menu and confirm
  the next primary click runs Sheet Report. Record the host versions and
  results.
