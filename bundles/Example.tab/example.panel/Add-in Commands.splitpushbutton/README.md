# Add-in Commands

## What it is

A split-push button with two ways to run the same read-only Revit external
command. The example DLL was built for Revit 2024.

## Revit behavior

Click the main area to run [Run Bundled Command](Run%20Bundled%20Command.invokebutton/README.md).
It opens Revit's **Invoke Button Example** task dialog. The command is
available with the bundled DLL in Revit 2024.

The menu also offers [Run Loaded Command](Run%20Loaded%20Command.linkbutton/README.md)
when its assembly is loaded from disk before pyRevit builds the ribbon. Use
the link example's setup instructions to make that choice available. Choosing
it opens the same task dialog and leaves Run Bundled Command in the main position.

## Bundle structure

| Bundle or file | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Lists the bundled command first so it stays primary. |
| [Run Bundled Command.invokebutton](Run%20Bundled%20Command.invokebutton/README.md) | Runs the DLL supplied with the example. |
| [Run Loaded Command.linkbutton](Run%20Loaded%20Command.linkbutton/README.md) | Binds to a DLL Revit already loaded from disk. |
| [SPEC.md](SPEC.md) | Placement, behavior, and validation. |
| [AGENTS.md](AGENTS.md) | Guidance for editing the example. |

[Split-push button starter](../../../_Templates/UI/template.splitpushbutton/README.md)
