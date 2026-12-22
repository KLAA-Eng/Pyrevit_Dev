# Counts contract

**Profile** · Installed pyRevit 7.0.0.26278 baseline.

| Field | Contract |
| --- | --- |
| Placement | `Counts.splitbutton` is a direct child of `Review Tools.stack`. |
| Metadata | [bundle.yaml](bundle.yaml) defines title and child layout. Each entry is an exact direct folder stem. |
| Orders | `Count Sheets`, then `Count Views`. |
| Documentation | [README.md](README.md) covers use. [AGENTS.md](AGENTS.md) covers editing and validation. |

In the 7.0 C# ribbon builder, a split button starts with its first available command and synchronizes the primary action with the last selection. The declared initial action is Count Sheets.

The container owns ribbon placement. Each command owns its own prerequisites,
runtime files, result, and side effects. Static verification checks the listed
children. Live ribbon behavior awaits a future disposable host.
[pyRevit layout reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/layout/) · [Task 18](../../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-18)
