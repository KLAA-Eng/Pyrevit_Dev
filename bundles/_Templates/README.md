# pyRevit bundle starter catalog

Use this catalog to choose a bundle type and find its starter. Paths are
relative to `bundles/`. The `UI/`, `Commands/`, and `Ribbon Controls/` folders
organize the starter library. Copy a starter into the appropriate position
in your extension. See the [example tab](../Example.tab/README.md) for a layout reference.

## Coverage and payload

The 7.0 baseline is the installed pyRevit `7.0.0.26278` build. The baseline
label records the version checked for this library. The checkbox requires
pyRevit 7.2.0 or later. Every starter uses `bundle.yaml` and the three
documents below. The payload column shows what else to supply or configure.

### UI bundles

Ribbon containers and command groups.

| Type | pyRevit profile | Allowed parent | Teaching payload | Generic starter |
| --- | --- | --- | --- | --- |
| `.tab` | 7.0 baseline | UI extension root | Panels and their `layout` order | [`_Templates/UI/template.tab`](UI/template.tab/README.md) |
| `.panel` | 7.0 baseline | Tab | Commands or groups and their `layout` order | [`_Templates/UI/template.panel`](UI/template.panel/README.md) |
| `.pulldown` | 7.0 baseline | Panel or stack | Command children, ordered through `layout` | [`_Templates/UI/template.pulldown`](UI/template.pulldown/README.md) |
| `.stack` | 7.0 baseline | Panel | Two or three ribbon items, including supported commands or command groups | [`_Templates/UI/template.stack`](UI/template.stack/README.md) |
| `.splitbutton` | 7.0 baseline | Panel or stack | Ordered commands. The last-used command becomes the primary action | [`_Templates/UI/template.splitbutton`](UI/template.splitbutton/README.md) |
| `.splitpushbutton` | 7.0 baseline | Panel or stack | Ordered commands. The first command stays the primary action | [`_Templates/UI/template.splitpushbutton`](UI/template.splitpushbutton/README.md) |

### Command bundles

| Type | pyRevit profile | Allowed parent | Teaching payload | Generic starter |
| --- | --- | --- | --- | --- |
| `.pushbutton` | 7.0 baseline | Panel, stack, or command group | `script.py` or another supported script entry point. Optional matching `config` for Shift-click | [`_Templates/Commands/_Template.pushbutton`](Commands/_Template.pushbutton/README.md) |
| `.urlbutton` | 7.0 baseline | Panel, stack, or command group | `hyperlink` in YAML | [`_Templates/Commands/Name.urlbutton`](Commands/Name.urlbutton/README.md) |
| `.smartbutton` | 7.0 baseline | Panel, stack, or command group | Python entry point with `__selfinit__` and a click action | [`_Templates/Commands/Name.smartbutton`](Commands/Name.smartbutton/README.md) |
| `.panelbutton` | 7.0 baseline | Panel, directly | Script entry point for the panel configuration launcher | [`_Templates/Commands/Name.panelbutton`](Commands/Name.panelbutton/README.md) |
| `.nobutton` | 7.0 baseline | Panel for the training example | Script entry point discoverable through pyRevit Search, with no ribbon item | [`_Templates/Commands/Name.nobutton`](Commands/Name.nobutton/README.md) |
| `.content` | 7.0 baseline | Panel, stack, or command group | Compatible original `.rfa` referenced by YAML `content` | [`_Templates/Commands/Name.content`](Commands/Name.content/README.md) |
| `.invokebutton` | 7.0 baseline | Panel, stack, or command group | YAML `assembly` and `command_class`, plus the built assembly | [`_Templates/Commands/Name.invokebutton`](Commands/Name.invokebutton/README.md) |
| `.linkbutton` | 7.0 baseline | Panel, stack, or command group | YAML `assembly` and `command_class` targeting an already-loaded add-in | [`_Templates/Commands/Name.linkbutton`](Commands/Name.linkbutton/README.md) |

Command groups are pulldowns, split buttons, and split-push buttons. The parent
column describes ribbon placement. The parser can discover some
children that contribute no ribbon item. Preserve the type suffix when copying,
choose a real folder stem, and use that exact stem in the parent's `layout`.
The installed Python parser skips names beginning with `.` or `_`. Use a named,
non-hidden folder for every copy, including copies of `_Template.pushbutton`.

### Ribbon Controls

Use a combo box to choose a member from the dropdown or a checkbox to
toggle a setting. The combo box starter documents the member formats and
event handlers. The checkbox starter documents the initial state and
event callbacks for pyRevit 7.2.0 and later.

| Type | pyRevit profile | Allowed parent | Teaching payload | Generic starter |
| --- | --- | --- | --- | --- |
| `.combobox` | 7.0 baseline | Panel, directly in the 7.0 C# ribbon builder | `members` in YAML, with optional Python initialization and event handlers | [`_Templates/Ribbon Controls/Name.combobox`](Ribbon%20Controls/Name.combobox/README.md) |
| `.checkbox` | 7.2.0+ | Panel or a stack of checkboxes | YAML `checked` default and optional Python callbacks | [`_Templates/Ribbon Controls/Name.checkbox`](Ribbon%20Controls/Name.checkbox/README.md) |

## Pushbutton entry points

Use the script format that matches the command’s runtime. A separate
Shift-click entry point uses the corresponding `config` filename.

| Runtime | Normal click | Optional Shift-click | Reference |
| --- | --- | --- | --- |
| IronPython | `script.py` | `config.py` | [Default starter](Commands/_Template.pushbutton/README.md) and [config example](Commands/config.pushbutton/README.md) |
| CPython | `script.py` with the CPython engine selected | `config.py` with the intended engine selected | [pyRevit CPython tutorial](https://docs.pyrevitlabs.io/latest/build-extensions/tutorials/first-cpython-command/) |
| C# or VB.NET | `script.cs` or `script.vb` | `config.cs` or `config.vb` | [pyRevit .NET scripts](https://docs.pyrevitlabs.io/latest/build-extensions/scripting/dotnet/) |
| Dynamo | `script.dyn` | `config.dyn` | [Dynamo pushbutton](Commands/dynamo_script-xx.pushbutton/README.md) |
| Grasshopper | `script.gh` or `script.ghx` | `config.gh` or `config.ghx` | [pyRevit Grasshopper scripts](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/command-bundles/#grasshopper-scripts) |

For a Python command with no separate config file, the main script can
check `EXEC_PARAMS.config_mode`. C# and VB.NET scripts can read
`ExecParams.ConfigMode`. Content buttons can use `content_alt` to supply
a second family for Shift-click.
[pyRevit click modes](https://docs.pyrevitlabs.io/latest/build-extensions/scripting/click-modes/)

Optional bundle files include help, tooltip media, icons, and local
dependencies in `lib/` or `bin/`.
[Command bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/command-bundles/)

## Starter documents

| Document | What it answers |
| --- | --- |
| `README.md` | Where do I find the bundle, and what happens when I use it? |
| `AGENTS.md` | What should I change when copying the bundle, and what should I recheck? |
| `SPEC.md` | Which files, loader entry points, prerequisites, and verification evidence define the contract? |

- [Tab starter](UI/template.tab/README.md)
- [Panel starter](UI/template.panel/README.md)
- [Default pushbutton starter](Commands/_Template.pushbutton/README.md)
- [Pushbutton starter with Shift-click settings](Commands/config.pushbutton/README.md)
- [Shared command script format](Commands/_Template.pushbutton/README.md#script-format)
- [Shared bundle metadata format](Commands/_Template.pushbutton/README.md#bundle-format)
- [Original API snippets](../_Snippets/README.md)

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

## Retained reference material

[Example panel](../Example.tab/example.panel/README.md) contains earlier
bundle placeholders and assets. The Commands folder also includes the
[Dynamo graph example](Commands/dynamo_script-xx.pushbutton/README.md),
[project-folder example](Commands/OpenProjectFolder-xx.pushbutton/README.md),
and [legacy invoke DLL reference](Commands/invoke_dll_button-xx/README.md).
