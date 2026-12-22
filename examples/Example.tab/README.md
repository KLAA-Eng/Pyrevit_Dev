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

## Ribbon artwork

The examples use transparent [Lucide](https://lucide.dev/icons/) outlines from
release [1.91.0](https://github.com/lucide-icons/lucide/releases/tag/1.91.0).
The source stroke is 1.5 units on Lucide's 24-unit canvas. Full-size controls
use 32 px exports and compact controls use 16 px exports.

| File | Ribbon theme | Foreground |
| --- | --- | --- |
| `icon.png` | Light | KLCharcoal `#1A252B` |
| `icon.dark.png` | Dark | KLWhite `#E5E4E2` |

The panel, stack, panel launcher, Search-only command, and checkbox keep their
artwork as reference files. Revit and pyRevit supply those controls' appearance.
Tab icon display depends on the host version and settings. The smartbutton
ships [state artwork](example.panel/Review%20Tools.stack/Review%20Toggle.smartbutton/README.md)
for each theme. [Lucide license](LICENSE.lucide.txt)

## Related templates

- [Tab template](../_Templates/UI/template.tab/README.md)
- [Bundle starter catalog](../_Templates/README.md)
