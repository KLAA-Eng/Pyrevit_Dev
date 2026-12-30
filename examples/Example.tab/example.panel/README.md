# Example panel

## What it is

A sample model review panel that shows how pyRevit bundle types fit
together. It includes project reports, ribbon controls, reference actions,
and examples of launching a Dynamo graph or a compiled command.

## Revit behavior

- Run [Model Summary](Model%20Summary.pushbutton/README.md) for a project
  overview. Use the [Panel Settings](Panel%20Settings.panelbutton/README.md)
  launcher to set its active-view preference. Shift-click
  [Model Checks](Model%20Checks.pushbutton/README.md) to choose which checks
  its own report includes.
- [Review Mode](Review%20Mode.combobox/README.md) and
  [Show Details](Show%20Details.checkbox/README.md) demonstrate control-local
  ribbon state. The checkbox requires pyRevit 7.2.0 or later.
- [Review Tools](Review%20Tools.stack/README.md) puts a toggle, a reference
  menu, and a report selector into three compact rows. The report selector
  uses the most recent menu choice as its primary action.
- [Add-in Commands](Add-in%20Commands.splitpushbutton/README.md) keeps its
  bundled Revit 2024 command as the primary action. The link command needs a
  compatible assembly loaded from disk before the ribbon is built.
- [Run Dynamo Graph](Run%20Dynamo%20Graph.pushbutton/README.md) uses Dynamo
  for Revit. [Find Review Tools](Find%20Review%20Tools.nobutton/README.md)
  provides a directory of review commands through pyRevit Search.

Check each example's prerequisites before copying it into an extension.

## Bundle structure

```text
Example.tab/
└── example.panel/
    ├── Model Summary.pushbutton/
    ├── Model Checks.pushbutton/                 # Shift-click configuration
    ├── Run Dynamo Graph.pushbutton/             # Dynamo entry point
    ├── Review Mode.combobox/
    ├── Show Details.checkbox/
    ├── Review Tools.stack/
    │   ├── Review Toggle.smartbutton/
    │   ├── References.pulldown/
    │   │   ├── Open pyRevit Guide.urlbutton/
    │   │   └── Place Lumber Family.content/
    │   └── Reports.splitbutton/
    │       ├── Wall Report.pushbutton/
    │       └── Sheet Report.pushbutton/
    ├── Add-in Commands.splitpushbutton/
    │   ├── Run Bundled Command.invokebutton/
    │   └── Run Loaded Command.linkbutton/
    ├── Panel Settings.panelbutton/
    └── Find Review Tools.nobutton/
```

The [panel metadata](bundle.yaml) orders immediate children by folder stem.
Each group orders its own children. Earlier reference folders and assets
live in the [archive](../../_archive/_Legacy/). See [SPEC.md](SPEC.md) for the
layout contract and [AGENTS.md](AGENTS.md) for editing guidance.

## Related templates

- [Panel template](../../_Templates/UI/template.panel/README.md)
- [Bundle starter catalog](../../_Templates/README.md)
