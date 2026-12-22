# Example tab

## What it is

Example is a reference tab for building pyRevit tools. Its single panel
shows how working examples of ribbon groups, commands, and controls fit
together. Example-specific code and sample assets live with their bundles.

## Revit behavior

The tab bundle sets the caption to **Example** and lists one panel. Copy a
bundle into a supported position in a pyRevit extension to try it. See the
panel guide for host versions and command prerequisites.

## Bundle structure

| Component | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the caption and lists the panel. |
| [example.panel/](example.panel/README.md) | Contains the named examples and a map of their hierarchy. |
| [SPEC.md](SPEC.md) | Defines the tab placement and layout. |
| [AGENTS.md](AGENTS.md) | Guides changes to the example tab. |

## Related templates

- [Tab template](../_Templates/UI/template.tab/README.md)
- [Bundle starter catalog](../_Templates/README.md)
