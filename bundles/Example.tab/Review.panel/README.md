# Review panel

The Review panel in [Drawing Review Lab](../README.md) groups tools for
inspecting drawings in an active Revit project. It demonstrates how the tab
registers a named panel and how that panel orders its own commands.

- [Sheet Summary](Sheet%20Summary.pushbutton/README.md) lists model sheets and
  counts placeholders separately.
- [Review Tools](Review%20Tools.stack/README.md) stacks the Reference pulldown
  and Counts split button.
- [View Reports](View%20Reports.splitpushbutton/README.md) keeps Report Active
  View as its primary action and offers Report Selection in the menu.

Ribbon verification requires the later disposable host.

Use the [generic panel starter](../../_Templates/Name.panel/README.md) when
creating a panel for a different ribbon. See the [panel contract](SPEC.md) for
the files and registration rules.
