# Review Tools contract

**Profile** · Installed pyRevit 7.0.0.26278 baseline.

| Field | Contract |
| --- | --- |
| Placement | `Review Tools.stack` is a direct child of `Review.panel`. |
| Metadata | [bundle.yaml](bundle.yaml) defines title and child layout. Each entry is an exact direct folder stem. |
| Orders | `Reference`, then `Counts`. |
| Documentation | [README.md](README.md) covers use. [AGENTS.md](AGENTS.md) covers editing and validation. |

The stack contains two supported controls in the 7.0 C# builder, one pulldown and one split button. The stack has no click action of its own.

The container owns ribbon placement. Each command owns its own prerequisites,
runtime files, result, and side effects. Static verification checks the listed
children. Live ribbon behavior awaits a future disposable host.
[pyRevit layout reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/layout/) · [Task 19](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-19)
