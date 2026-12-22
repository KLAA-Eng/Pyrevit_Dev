# References pulldown contract

## Identity

| Field | Value |
| --- | --- |
| Bundle type | `.pulldown` |
| Parent | `Review Tools.stack`, a compatible stack, or a panel |
| pyRevit reference profile | 7.0.0.26278 baseline |
| Live Revit verification | Pending |

## Bundle contract

`title` sets the label on the ribbon. `layout` lists the immediate children
by stem. Open pyRevit Guide comes first and Place Lumber Family comes second.
The pulldown opens the menu and delegates the selected action to its child.

[Pulldown starter contract](../../../../_Templates/UI/template.pulldown/SPEC.md)

## Validation

- Run `python -m unittest discover -s tests -p bundle_training_test.py` from the
  repository root to verify the child stems and order.
- In a compatible host, open the menu and check the two labels in order.
  Exercise each item according to its own SPEC and record the host versions.
