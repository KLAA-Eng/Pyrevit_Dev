# View Reports contract

**Profile** · Installed pyRevit 7.0.0.26278 baseline.

| Field | Contract |
| --- | --- |
| Placement | `View Reports.splitpushbutton` is a direct child of `Review.panel`. |
| Metadata | [bundle.yaml](bundle.yaml) defines title and child layout. Each entry is an exact direct folder stem. |
| Orders | `Report Active View`, then `Report Selection`. |
| Documentation | [README.md](README.md) covers use. [AGENTS.md](AGENTS.md) covers editing and validation. |

The first available command stays primary in the 7.0 C# split-push builder. The menu provides Report Selection as an alternative that leaves the first action in place.

The container owns ribbon placement. Each command owns its own prerequisites,
runtime files, result, and side effects. Static verification checks the listed
children. Live ribbon behavior awaits a future disposable host.
[pyRevit layout reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/layout/) · [Task 22](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-22)
