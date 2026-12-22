# Drawing Review Lab

Drawing Review Lab is a fictional Revit ribbon tab for learning how pyRevit
bundles fit together. Its examples show the files a tool needs, where the tool
appears on the ribbon, and what it does before you run it.

- [Review panel](Review.panel/README.md) groups drawing inspection commands.
- [Sheet Summary](Review.panel/Sheet%20Summary.pushbutton/README.md) lists model
  sheets and counts placeholders in the active project.

The registered panel and command have passed static checks. Live use requires
a later disposable pyRevit extension and a training project for the report.

Use the [starter catalog](../_Templates/README.md) to find reusable templates
and their fictional counterparts. See the [tab contract](SPEC.md) for the
bundle inventory and the [task checklist](../../docs/plans/pyrevit-bundle-training-tasks.md)
for delivery status.
