# Tab starter

Use this starter to give related commands their own tab on the Revit ribbon.
At load time, pyRevit places the tab's panels in the order you specify.
The baseline for this starter is pyRevit 7.0.

1. Copy `Name.tab` directly under the root of an existing pyRevit UI
   extension and choose a meaningful folder name such as `Project Review.tab`.
2. Set `title` in [bundle.yaml](bundle.yaml) to match the chosen tab name.
3. Add named `.panel` folders directly inside the tab. Place commands within
   the panels and list the panel folder stems in `layout`, preserving their
   spelling and case. Use one entry per panel in the desired ribbon order.

Use this layout once `Overview.panel` and `Reports.panel` exist in
`Project Review.tab`.

```yaml
title: Project Review
layout:
  - Overview
  - Reports
```

The starter ships with `layout: []` so you can fill it in as panels are added.
A visible ribbon example requires a configured Revit host and at least one
populated panel. See the [technical contract](SPEC.md) and
[starter catalog](../../README.md).
