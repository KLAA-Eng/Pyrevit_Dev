# Invoke a command from a bundle assembly

Copy the starter to a panel or compatible command group and name the folder `<Command>.invokebutton`. Build a compatible assembly that implements `IExternalCommand`, put the DLL in the new bundle’s `lib/` folder, and update `assembly` and `command_class` in `bundle.yaml`. Clicking the ribbon control runs that command.

A built DLL for the host Revit API and runtime. The YAML values are copy-time placeholders.

See the [bundle contract](SPEC.md) and [copy guidance](AGENTS.md).
