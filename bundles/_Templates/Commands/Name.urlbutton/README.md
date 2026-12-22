# URL button starter

## What it is

A `.urlbutton` opens a web address from the Revit ribbon. Use it to give
users quick access to team standards, documentation, or other references.

## Revit behavior

A normal click opens the `hyperlink` destination in the default browser. This
starter opens the pyRevit 7.0 extension reference. The destination needs to
be reachable from the user's workstation.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the title, tooltip, attribution, and browser destination. |
| [SPEC.md](SPEC.md) | Technical contract and verification. |
| [AGENTS.md](AGENTS.md) | Guidance for adapting and checking the bundle. |

## Ribbon icons

Add `icon.png` for the light ribbon and `icon.dark.png` for the dark ribbon.
`icon.png` serves both themes when the dark variant is absent.
[KLCode ribbon icon library](../../../../lib/_icons/ribbon/)

## Related templates

- [_Template.pushbutton](../_Template.pushbutton/README.md) runs a script when the ribbon button is clicked.
