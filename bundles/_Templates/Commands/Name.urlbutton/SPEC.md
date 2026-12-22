# URL button starter contract

**Profile** · Installed pyRevit 7.0.0.26278 baseline.

| Field | Contract |
| --- | --- |
| Placement | A named `.urlbutton` under a panel, a compatible stack, or a command group. |
| Loader input | [bundle.yaml](bundle.yaml) supplies the title and the `hyperlink` destination. |
| Documentation | [README.md](README.md) covers use and [AGENTS.md](AGENTS.md) covers copy guidance. |
| Source and assets | The URL bundle uses no command script. Optional icons can be added. |
| Tool ID | `replace-with-stable-command-id` |
| Path aliases | `bundles/_Templates/Commands/Name.urlbutton`, `bundles/_Templates/Name.urlbutton` |
| Version inputs | `bundle.yaml` |
| Tool version | `v0.0` |
| Status/origin | Original generic training starter, unreleased `v0.0`. |

Set `hyperlink` in `bundle.yaml` to an absolute URL. The starter uses the public pyRevit 7.0 extension reference.

The host opens the configured URL in the default browser. An accessible network destination and a configured browser are needed to view it. The bundle contains no script or model operation.

Validate metadata and links statically. Test opening the destination in a future disposable host.
[7.0 URL metadata](https://github.com/pyrevitlabs/pyRevit/blob/ccc49398b26fece01eb16ac3c773070c86d9becc/dev/pyRevitLoader/pyRevitExtensionParser/ExtensionParser.cs#L1085-L1090) · [Task 9](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-9)

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.21.2026 | Introduces a generic URL button starter. | Introduction diff for this path. |
