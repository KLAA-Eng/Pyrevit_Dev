# Run Bundled Command

## What it is

An invoke button that runs the compiled Revit external command supplied
with the example. It is the main action of [Add-in Commands](../README.md).

## Revit behavior

In Revit 2024, click the main area of the split-push button. The external
command opens a Revit task dialog titled **Invoke Button Example** with the message
`The bundled TrainingCommands.dll command ran.` It uses read-only
transaction mode and makes no project changes.

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the label, supported Revit version, relative DLL path, and command class. |
| [bin/Revit2024/TrainingCommands.dll](bin/Revit2024/TrainingCommands.dll) | Compiled Revit 2024 sample assembly. |
| [source/](source/) | Sample C# command and build project. |
| [SPEC.md](SPEC.md) | Technical contract and validation. |
| [AGENTS.md](AGENTS.md) | Guidance for editing the bundle. |

## Rebuild the example

The DLL is supplied. To rebuild it, run
`dotnet build source/TrainingCommands.csproj -c Release` from this bundle
folder with the .NET Framework 4.8 targeting pack and Revit 2024 API
assemblies installed. Set `RevitApiDir` if the API files are in a custom
directory. Copy `source/bin/Release/net48/TrainingCommands.dll` to
`bin/Revit2024/TrainingCommands.dll`. Keep that versioned subfolder so the
[link example](../Run%20Loaded%20Command.linkbutton/SPEC.md) exercises
loaded assembly lookup.

[Invoke button starter](../../../../_Templates/Commands/template.invokebutton/README.md)
