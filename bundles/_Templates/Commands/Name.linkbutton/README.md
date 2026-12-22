# Link a command from an already-loaded Revit add-in

Copy the starter to a panel or compatible command group and name the folder `<Command>.linkbutton`. Set the assembly filename and fully qualified command class in `bundle.yaml`. Click the ribbon control after the companion add-in has loaded in Revit.

A compatible external add-in whose assembly is loaded before pyRevit creates the control. The YAML values are copy-time placeholders.

See the [bundle contract](SPEC.md) and [copy guidance](AGENTS.md).
