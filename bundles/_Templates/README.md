# pyRevit bundle starter catalog

Use this catalog to choose a bundle type, find its generic starter, and locate its
Drawing Review Lab counterpart. Paths are relative to `bundles/`. The [task
checklist](../../docs/plans/pyrevit-bundle-training-tasks.md) tracks delivery. A
listed path may be scheduled for a later checkpoint.

## Coverage and payload

The 7.0 baseline is the installed pyRevit `7.0.0.26278` build. The baseline
label records the version checked for this library. The checkbox requires
pyRevit 7.2.0 or later and its runtime verification is pending. Every starter
and example uses `bundle.yaml` and the three documents below. The payload column
shows what else to supply or configure.

| Type | pyRevit profile | Allowed parent | Teaching payload | Generic starter | Fictional example |
| --- | --- | --- | --- | --- | --- |
| `.tab` | 7.0 baseline | UI extension root | Panels and their `layout` order | `_Templates/Name.tab` | `Example.tab` |
| `.panel` | 7.0 baseline | Tab | Commands or groups and their `layout` order | `_Templates/Name.panel` | `Example.tab/Review.panel` |
| `.pushbutton` | 7.0 baseline | Panel, stack, or command group | `script.py` or another supported script entry point. Optional matching `config` for Shift-click | `_Templates/_Template.pushbutton` | `Example.tab/Review.panel/Sheet Summary.pushbutton` |
| `.urlbutton` | 7.0 baseline | Panel, stack, or command group | `hyperlink` in YAML | `_Templates/Name.urlbutton` | `Example.tab/Review.panel/Review Tools.stack/Reference.pulldown/Bundle Guide.urlbutton` |
| `.pulldown` | 7.0 baseline | Panel or stack | Command children, ordered through `layout` | `_Templates/Name.pulldown` | `Example.tab/Review.panel/Review Tools.stack/Reference.pulldown` |
| `.stack` | 7.0 baseline | Panel | Two or three ribbon items, including supported commands or command groups | `_Templates/Name.stack` | `Example.tab/Review.panel/Review Tools.stack` |
| `.splitbutton` | 7.0 baseline | Panel or stack | Ordered commands. The last-used command becomes the primary action | `_Templates/Name.splitbutton` | `Example.tab/Review.panel/Review Tools.stack/Counts.splitbutton` |
| `.splitpushbutton` | 7.0 baseline | Panel or stack | Ordered commands. The first command stays the primary action | `_Templates/Name.splitpushbutton` | `Example.tab/Review.panel/View Reports.splitpushbutton` |
| `.smartbutton` | 7.0 baseline | Panel, stack, or command group | Python entry point with `__selfinit__` and a click action | `_Templates/Name.smartbutton` | `Example.tab/Review.panel/Review Flag.smartbutton` |
| `.combobox` | 7.0 baseline | Panel, directly in the 7.0 C# ribbon builder | `members` in YAML, with optional Python initialization and event handlers | `_Templates/Name.combobox` | `Example.tab/Review.panel/Report Mode.combobox` |
| `.panelbutton` | 7.0 baseline | Panel, directly | Script entry point for the panel configuration launcher | `_Templates/Name.panelbutton` | `Example.tab/Review.panel/Review Settings.panelbutton` |
| `.nobutton` | 7.0 baseline | Panel for the training example | Script entry point discoverable through pyRevit Search, with no ribbon item | `_Templates/Name.nobutton` | `Example.tab/Review.panel/Show Training Context.nobutton` |
| `.content` | 7.0 baseline | Panel, stack, or command group | Compatible original `.rfa` referenced by YAML `content` | `_Templates/Name.content` | `Example.tab/Integrations.panel/Place Training Marker.content` |
| `.invokebutton` | 7.0 baseline | Panel, stack, or command group | YAML `assembly` and `command_class`, plus the built assembly | `_Templates/Name.invokebutton` | `Example.tab/Integrations.panel/Invoke Training Report.invokebutton` |
| `.linkbutton` | 7.0 baseline | Panel, stack, or command group | YAML `assembly` and `command_class` targeting an already-loaded add-in | `_Templates/Name.linkbutton` | `Example.tab/Integrations.panel/Link Training Report.linkbutton` |
| `.checkbox` | 7.2.0+ | Panel or a stack of checkboxes | YAML `checked` default and optional Python callbacks | `_Templates/Name.checkbox` | `Example.tab/Integrations.panel/Show Training Details.checkbox` |

Command groups are pulldowns, split buttons, and split-push buttons. The parent
column describes ribbon placement for the lesson. The parser can discover some
children that contribute no ribbon item. Preserve the type suffix when copying,
choose a real folder stem, and use that exact stem in the parent's `layout`.
The installed Python parser skips names beginning with `.` or `_`. Use a named,
non-hidden folder for every copy, including copies of `_Template.pushbutton`.

## Starter documents

| Document | What it answers |
| --- | --- |
| `README.md` | Where do I find the bundle, and what happens when I use it? |
| `AGENTS.md` | What should I change when copying the bundle, and what should I recheck? |
| `SPEC.md` | Which files, loader entry points, prerequisites, and verification evidence define the contract? |

- [Tab starter](Name.tab/README.md)
- [Panel starter](Name.panel/README.md)
- [Canonical pushbutton starter](_Template.pushbutton/README.md)
- [Drawing Review Lab tab](../Example.tab/README.md)
- [Original API snippets](_Snippets/README.md)

## Loader evidence

The installed 7.0 source at `pyrevitlib/pyrevit/extensions/` supplies the
baseline suffixes (`__init__.py`), containment (`components.py`), name filtering
(`parser.py`), and layout metadata behavior (`genericcomps.py`). The installed
source and the versioned reference establish the baseline statically. The C#
stack builder limits which discovered children become ribbon items.
[pyRevit 7.0 extension reference](https://docs.pyrevitlabs.io/7.0/extensions/) ·
[7.0 C# stack builder](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitAssemblyBuilder/UIManager/Builders/StackBuilder.cs) ·
[7.0 C# split button builder](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitAssemblyBuilder/UIManager/Buttons/SplitButtonBuilder.cs)

Use the current references for bundle-specific payloads and the newer checkbox.
[UI bundles](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/ui-bundles/) ·
[Command bundles](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/command-bundles/) ·
[Advanced bundles](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/advanced-bundles/) ·
[Checkbox bundles](https://docs.pyrevitlabs.io/latest/extensions/#bundle-structure)
