# Reference contract

**Profile** · Installed pyRevit 7.0.0.26278 baseline.

| Field | Contract |
| --- | --- |
| Placement | `Reference.pulldown` is a direct child of `Review Tools.stack`. |
| Metadata | [bundle.yaml](bundle.yaml) defines title and child layout. Each entry is an exact direct folder stem. |
| Orders | `Bundle Guide`. |
| Documentation | [README.md](README.md) covers use. [AGENTS.md](AGENTS.md) covers editing and validation. |

The pulldown presents one URL command. The `Bundle Guide` layout entry resolves to the metadata-only `.urlbutton`.

The container owns ribbon placement. Each command owns its own prerequisites,
runtime files, result, and side effects. Static verification checks the listed
children. Live ribbon behavior awaits a future disposable host.
[pyRevit layout reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/layout/) · [Task 15](../../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-15)
