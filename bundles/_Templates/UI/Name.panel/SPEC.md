# Panel starter contract

**Profile** · pyRevit 7.0 baseline.

The loader discovers a named `.panel` directly under a `.tab`. A panel can
contain commands, `.pulldown`, `.splitbutton`, `.splitpushbutton`, and `.stack`.
Tabs and panels cannot be nested inside it. Each group applies its own child
rules. Use the [catalog](../../README.md) for special command placement.

| File | Contract |
| --- | --- |
| [bundle.yaml](bundle.yaml) | `title` is the display label. `layout` orders children by their exact case-sensitive folder stems without suffixes. |
| [README.md](README.md) | Copy steps and expected ribbon location. |
| [AGENTS.md](AGENTS.md) | Editing and verification guidance. |
| `SPEC.md` | Loader and payload contract. |

The starter leaves `layout` empty until children exist. In an explicit layout,
list each intended visible child in order. An unlisted child can still appear
with the 7.0 C# loader. A panel that needs settings uses one direct
`.panelbutton`. Its own script supplies the action and the host supplies the
launcher icon and availability. [pyRevit layout reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/layout/) ·
[Panel-button reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/#panel-button-bundle)

The panel has no script, external dependencies, model effects, or cancellation
path. If a layout name is misspelled or the child is ineligible, check the
child's folder name, parent, and suffix before loading the panel. The starter
was checked statically against the installed 7.0 containment rules. Ribbon
rendering can be verified once a populated panel is loaded in a disposable host.
