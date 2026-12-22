# Stack Template

## What it is

A `.stack` bundle places two or three compact ribbon controls in a vertical
group within a panel.

## Revit behavior

The controls appear in the order in `layout`. Each visible pushbutton or
command group occupies one spot. A stack has no separate clickable action or
visible group caption.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Lists the controls in order. The example names stand in for two eligible child bundles. |
| [SPEC.md](SPEC.md) | Describes placement, inputs, and how to verify the bundle. |
| [AGENTS.md](AGENTS.md) | Gives coding agents instructions for adapting the bundle. |

## Related templates

- [Panel template](../template.panel/README.md) provides the parent container.
- [Pulldown template](../template.pulldown/README.md) provides a menu that can occupy one stack position.
