# Drawing Review Lab

Drawing Review Lab is a fictional Revit ribbon tab for learning how pyRevit
bundles fit together. Its examples show the files a tool needs, where the tool
appears on the ribbon, and what it does before you run it.

| Ribbon location | What to try | Verification and prerequisites |
| --- | --- | --- |
| [Review](Review.panel/README.md) | Start with [Sheet Summary](Review.panel/Sheet%20Summary.pushbutton/README.md) in a training project. Use Shift-click to change its local display preference. Explore the menus and ribbon controls from the panel index. | Static checks passed on the 7.0 baseline. Live ribbon and model checks are pending. |
| [Integrations](Integrations.panel/README.md) | Try the content, invoke, and link examples after preparing their prerequisites. Look for Show Training Details in pyRevit 7.2 or later. | The C# companion builds against Revit 2026.5. The original family fixture, assembly staging and loading, and live checkbox behavior remain pending. |

The [starter-to-example index](../_Templates/README.md#coverage-and-payload)
pairs each bundle type with a copyable generic starter and a lab example.
The [tab contract](SPEC.md) describes the layout and the checks for a future
disposable host. The
[task checklist](../../docs/plans/pyrevit-bundle-training-tasks.md) records
the delivery evidence.
