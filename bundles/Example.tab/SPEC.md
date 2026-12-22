# Drawing Review Lab tab contract

**Profile** · Installed pyRevit 7.0.0.26278 baseline.

| Field | Contract |
| --- | --- |
| Bundle and invocation | `Example.tab` is a UI container with the displayed title `Drawing Review Lab`. pyRevit reads its metadata during ribbon creation from a configured UI extension root. |
| Input files | [bundle.yaml](bundle.yaml) supplies the tab title and panel layout. [README.md](README.md) is the human index and [AGENTS.md](AGENTS.md) records copy and editing guidance. This page owns the loader contract. |
| Placement | The lab places named `.panel` children directly under the tab. A layout entry is the case-sensitive child folder stem, without the `.panel` suffix. |
| Layout | `Review` resolves to the direct [Review panel](Review.panel/SPEC.md). |
| First command | The Review panel registers [Sheet Summary](Review.panel/Sheet%20Summary.pushbutton/SPEC.md). It reports sheet information from the active project without a model transaction. |
| Runtime effects | Tab creation affects the ribbon only. The tab has no script, external dependency, model operation, or cancellation path. Each child command documents its own runtime and prerequisites. |

The C# tab builder uses the YAML title to create the ribbon tab. The parser
retains the folder stem `Example` as the bundle name.
[Installed-release tab builder](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitAssemblyBuilder/UIManager/Builders/TabBuilder.cs#L39-L44)

The retained `.panel` directory is a legacy placeholder with an empty stem and
old metadata, including repeated YAML keys. The Python parser skips names
beginning with a dot. The 7.0 C# parser can recognize that suffix, and the C#
layout resolver appends unlisted parsed children. The layout controls the
teaching order while the legacy tree is still present.
Before a future host trial, include only completed teaching bundles in the
disposable host copy. [Installed-release C# parser source](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitExtensionParser/ExtensionParser.cs#L1048-L1079) ·
[C# layout resolution](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitExtensionParser/ExtensionParser.cs#L638-L727)

Verification covers the tab YAML, local links, and the Review panel's
parent-child layout. A live ribbon check awaits
a later disposable host. [Generic tab contract](../_Templates/Name.tab/SPEC.md) ·
[Task 5](../../docs/plans/pyrevit-bundle-training-tasks.md#task-5)
