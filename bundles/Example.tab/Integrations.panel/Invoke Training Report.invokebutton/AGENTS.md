# Maintain Invoke Training Report

Read the [bundle contract](SPEC.md) before changing the command. Build the companion locally, put `TrainingCommands.dll` under this bundle’s `lib/`, and check the assembly filename and fully qualified command class against `bundle.yaml`. Keep the matching DLL and Revit API build together when changing the target host.

Use the exact suffixless folder stem in the [panel layout](../bundle.yaml). Recheck its metadata, payload, and documented host prerequisites after editing.
