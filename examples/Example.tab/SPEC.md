# Example tab contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/Example.tab` |
| Bundle type | `.tab` |
| Placement for reuse | Directly under a UI `.extension` root |
| Eligible children | Named `.panel` folders |
| Live Revit verification | Pending |

## Behavior and scope

The [example panel](example.panel/README.md) is the tab's sole direct panel.
The repository copy is reference material. Each example has a contract and
host prerequisites for reuse in a pyRevit extension.

## Bundle contract

- [bundle.yaml](bundle.yaml) sets the caption to **Example**.
- `layout` contains `example`, the exact stem of `example.panel`.
- The [panel SPEC](example.panel/SPEC.md) defines child placement and order.

## Validation

### Automated checks

- Run `python -m unittest discover -s tests -p bundle_training_test.py` to
  validate the reference hierarchy and completeness.
- Run `python -m unittest discover -s tests -p tool_metadata_test.py` to
  validate command and ribbon control metadata.

### Live Revit checks

If using the tab in a compatible extension, verify the **Example** caption
and the single panel. Check the panel and each installed command against its
own SPEC.
