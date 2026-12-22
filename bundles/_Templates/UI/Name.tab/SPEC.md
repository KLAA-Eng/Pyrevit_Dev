# Tab starter contract

| Field | Contract |
| --- | --- |
| Bundle type | `.tab`, a UI container at the root of a pyRevit `.extension` |
| Starter naming | A meaningful folder stem followed by `.tab`. Use a stem that begins with neither `.` nor `_`. |
| Child bundles | Immediate named `.panel` children |
| Runtime input | `bundle.yaml` contains `title` and a `layout` list of direct panel folder stems. List entries in ribbon order and match spelling and case. |
| Copy placeholders | Replace the folder stem and `title` value `Name`. Populate `layout: []` as panels are supplied. |
| File inventory | `bundle.yaml` supplies the layout and title. `README.md`, `AGENTS.md`, and `SPEC.md` provide human and agent guidance. |
| Runtime and effects | pyRevit reads the tab at ribbon load. Effects are limited to the ribbon. Execution, model effects, and cancellation are defined by the child commands. |

The installed pyRevit 7.0.0.26278 Python loader defines `Tab` and its panel-only
containment in `extensions/components.py`. `extensions/genericcomps.py`
resolves layout entries by exact child stem. An empty layout uses the
discovered components. List each intended panel explicitly. The 7.0 C# loader
can append panels omitted from an explicit layout. [pyRevit 7.0 extension reference](https://docs.pyrevitlabs.io/7.0/extensions/) ·
[Tab bundle reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/ui-bundles/#tab-ui-bundle) ·
[Layout reference](https://docs.pyrevitlabs.io/latest/build-extensions/bundles/layout/)

Verification is static for the starter metadata and containment. Live ribbon
verification awaits a later disposable host with a populated tab.
[Task 2](../../../../docs/plans/pyrevit-bundle-training-tasks.md#task-2)
