# Invoke button starter

## What it is

An `.invokebutton` runs a Revit external command from a compiled DLL. Use it
when you can supply a compatible assembly with the bundle.

## Revit behavior

In Revit 2024, a normal click runs the bundled sample and opens an
Invoke Button Example dialog. The sample uses a read-only command.
For a different Revit version, rebuild against its API and update the
version bounds in `bundle.yaml`.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the ribbon metadata, assembly filename, and external command class. |
| [bin/TrainingCommands.dll](bin/TrainingCommands.dll) | Compiled Revit 2024 sample assembly. |
| [source/](source/) | C# sample and build project. |
| [SPEC.md](SPEC.md) | Technical contract and verification. |
| [AGENTS.md](AGENTS.md) | Guidance for adapting and checking the bundle. |

## Build the example

From the bundle folder, run `dotnet build source/TrainingCommands.csproj -c Release`
with the .NET Framework 4.8 targeting pack and Revit 2024 installed. Copy
`source/bin/Release/net48/TrainingCommands.dll` to the bundle’s `bin/` folder.
Set `RevitApiDir` if Revit is installed in a different directory.

## Ribbon icons

Add `icon.png` for the light ribbon and `icon.dark.png` for the dark ribbon.
`icon.png` serves both themes when the dark variant is absent.
[KLCode ribbon icon library](../../../../lib/_icons/ribbon/)

## Related templates

- [Link button](../template.linkbutton/README.md) uses a command from an add-in Revit already loaded.
