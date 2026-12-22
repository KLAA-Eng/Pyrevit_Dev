# Panel starter

A panel groups related tools within a Revit ribbon tab. Once its children are
in place, the panel shows its commands and groups in the configured order. It
uses the pyRevit 7.0 training baseline.

1. Copy this folder directly under a named `.tab`. Rename `Name.panel` to the
   panel name you want, such as `Review.panel`, and update `title` in
   [bundle.yaml](bundle.yaml).
2. Add the command and group bundles the panel will contain. To order them,
   replace the empty `layout` with their exact folder stems in display order.
   This layout puts `Inspect.pushbutton` before `References.pulldown`.

   ```yaml
   layout:
     - Inspect
     - References
   ```

3. Add the panel's stem, such as `Review`, to the parent tab's layout. Follow
   the [tab starter](../Name.tab/README.md) for that entry.

A configuration action belongs in one direct `.panelbutton` child. It appears
as the small launcher in the panel corner and runs the child command's script.
See [SPEC.md](SPEC.md) for the payload and containment rules.
