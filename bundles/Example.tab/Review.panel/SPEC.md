# Review panel contract

**Profile** · Installed pyRevit 7.0.0.26278 baseline.

| Field | Contract |
| --- | --- |
| Bundle identity | `Review.panel` is a direct child of `Example.tab`. The [tab layout](../bundle.yaml) contains `Review`, the exact panel folder stem. |
| Panel metadata | [bundle.yaml](bundle.yaml) sets the visible title `Review` and orders the panel's direct child bundles by their exact folder stems. |
| Document inventory | [README.md](README.md) is the human index. [AGENTS.md](AGENTS.md) gives the editing and verification rules. This page records the technical contract. |
| Command layout | `Sheet Summary`, `Review Tools`, `View Reports`, `Review Flag`, `Report Mode`, and `Review Settings` resolve to the direct child folder stems. The panel launcher hosts Review Settings. |
| Search command | `Show Training Context.nobutton` has no visible layout entry. |
| Runtime effects | pyRevit reads the metadata during ribbon creation. The panel has no script, external dependency, model operation, or cancellation path. Child commands own their execution contracts. |

The [generic panel contract](../../_Templates/Name.panel/SPEC.md) defines
eligible child bundle types. The [tab contract](../SPEC.md) documents loader
behavior and the future disposable host. This panel's parent layout and YAML
can be verified statically. Ribbon verification follows once the panel is
populated and loaded in that host.
