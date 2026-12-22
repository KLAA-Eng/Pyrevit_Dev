# Run Loaded Command

## What it is

A link button that exposes a loaded external command in the
[Add-in Commands](../README.md) menu. It uses the same read-only command as
[Run Bundled Command](../Run%20Bundled%20Command.invokebutton/README.md).

## Revit behavior

Once the sample command is available in the menu, choosing it opens the
same Revit task dialog as the bundled command, titled **Invoke Button
Example**. Run Bundled Command stays in the split-push button's main position.

### Prepare the Revit 2024 example

Use the [supplied sample DLL](../Run%20Bundled%20Command.invokebutton/bin/Revit2024/TrainingCommands.dll)
from your copy of the tab. With Revit closed, save the sample below as
`TrainingCommands.addin` in your Revit 2024 user add-ins folder,
`%APPDATA%\Autodesk\Revit\Addins\2024`. Substitute the absolute path to
your DLL in `Assembly`. Escape any ampersands in the path as `&amp;`.

```xml
<?xml version="1.0" encoding="utf-8"?>
<RevitAddIns>
  <AddIn Type="Command">
    <Assembly>C:\Training\TrainingCommands.dll</Assembly>
    <AddInId>20a71738-a8ca-4402-a36a-7878823a71a0</AddInId>
    <FullClassName>Example.TrainingReport</FullClassName>
    <Text>Training Report</Text>
    <VendorId>EXMP</VendorId>
  </AddIn>
</RevitAddIns>
```

1. Start Revit 2024 and open a project.
2. Choose **Add-Ins → External Tools → Training Report** and close the confirmation
   dialog. Do this before clicking Run Bundled Command in this Revit session.
3. Use **Reload** in pyRevit in the same session to rebuild the ribbon after
   the native command loads the DLL.
4. Open the Add-in Commands menu and choose **Run Loaded Command**. The
   **Invoke Button Example** dialog confirms that the shared command ran.

The link requires a loaded assembly with a usable file location. Registering
a command makes it available to run. Run it explicitly before reloading
pyRevit. For a different add-in, load its compatible command assembly through
its own documented workflow, then set its assembly and class in
[bundle.yaml](bundle.yaml).

[Autodesk Revit add-in registration guide](https://help.autodesk.com/cloudhelp/2024/ENU/Revit-API/files/Revit_API_Developers_Guide/Introduction/Add_In_Integration/Revit_API_Revit_API_Developers_Guide_Introduction_Add_In_Integration_Add_in_Registration_html.html)

## Bundle structure

| File | Purpose |
| --- | --- |
| [bundle.yaml](bundle.yaml) | Sets the ribbon label, compatible Revit version, assembly name, and command class. |
| [SPEC.md](SPEC.md) | Assembly lookup contract and validation. |
| [AGENTS.md](AGENTS.md) | Guidance for adapting the bundle. |

[Link button starter](../../../../_Templates/Commands/template.linkbutton/README.md)
