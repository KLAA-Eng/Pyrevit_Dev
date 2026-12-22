# Pushbutton Template contract

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `examples/_Templates/Commands/template.pushbutton` |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `examples/_Templates/Commands/template.pushbutton`, `bundles/_Templates/Commands/template.pushbutton`, `bundles/_Templates/Commands/_Template.pushbutton`, `bundles/_Templates/_Template.pushbutton`, formerly `KL&A Tools_dev.tab/05 DevSandbox.panel/_Templates/_Template.pushbutton` |
| Version inputs | `bundle.yaml`, `script.py` |
| Maturity | Copyable training template |
| Tool version | `v2.3` |
| Status/origin | Unreleased training template derived from the KL&A DevSandbox starter credited to Erik Frits and KL&A. The displayed authors and door-review workflow are fictional. |
| Maintainer | KL&A |
| Revit versions live-tested | Pending |

## Behavior and scope

- **Availability** — `context: selection` requires an active Revit document
  and at least one selected element.
- **Normal click** — `script.py` reads the active document and prints
  `⌨️ALT+CLICK to open Source-Code Location.` in the pyRevit output window.
  Model access is read-only.
- **Alt-click** — pyRevit opens the script location in File Explorer.

The door-review workflow in the tooltip and help is fictional sample content.

## Bundle contract

The canonical bundle is stored outside the extension ribbon tree. Validate
it in Revit using a named copy in an eligible panel, stack, or command group.

| Component | Contract |
| --- | --- |
| [script.py](script.py) and [bundle.yaml](bundle.yaml) | The script title matches the YAML title, and the script version matches the tooltip and tool version below. |
| Revit version bounds | The YAML declares a load range of Revit 2024 through 2027. |
| [help.html](help.html) | F1 uses the bundled page by default. The example `help_url` is commented out. An active `help_url` takes precedence. |
| `icon.png` and `icon.dark.png` | pyRevit uses the matching ribbon theme asset, with `icon.png` as the fallback when the dark icon is absent. |

See the [human-facing README](README.md) for the bundle overview and
[AGENTS.md](AGENTS.md) for implementation guidance.

## Validation

### Automated checks

- Run `python -m unittest discover -s tests -p tool_metadata_test.py` to verify
  the matching metadata, SPEC history entries, and default starter entry point.
- Run `python -m unittest discover -s tests -p bundle_training_test.py` to verify
  the starter catalog and reference layout.
- Compile `script.py` with the target IronPython engine.

### Live Revit checks

| Scenario | Expected result |
| --- | --- |
| Active project with selection cleared | The ribbon button is disabled. |
| At least one element selected | The ribbon button is enabled. A normal click prints the Alt-click reminder in pyRevit output. |
| Alt-click the enabled button | File Explorer opens at the script location. |
| Hover over the button and press F1 | The bundled `help.html` opens with the default metadata. |

Record the Revit and pyRevit versions with live results. See the
[default template README](README.md#revit-behavior) for a user-facing description of these actions.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v2.3` | Unreleased | 10.02.2026 | Adopted the example title, metadata, and help content for the canonical template. | `25bf5e0` records the template example and bundled help. |

The tooltip uses three fictional updates to illustrate formatting. Use the
copied command’s identity, version inputs, and Git-backed delivery history
when creating its SPEC. [Repository tool versioning](../../../../docs.ai/TOOL_VERSIONING.md)
