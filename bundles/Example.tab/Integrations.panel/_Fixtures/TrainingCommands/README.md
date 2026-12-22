# Training report companion command

The [invoke](../../Invoke%20Training%20Report.invokebutton/README.md) and
[link](../../Link%20Training%20Report.linkbutton/README.md) bundles share
`DrawingReviewLab.ReportTrainingContext` in `TrainingCommands.dll`.
The command reports the active document and view with read-only Revit API
access.

## Build

Use the .NET 10 SDK and a Revit 2026.5 install. The project references
`RevitAPI.dll` and `RevitAPIUI.dll` from that install. The default path is
`C:\Program Files\Autodesk\Revit 2026`. To use a different location, pass
`-p:RevitInstallDir="C:\path\to\Revit 2026"` to the build.

From this directory, run

```powershell
dotnet build .\TrainingCommands.csproj -c Release
```

The output is `bin/Release/net10.0-windows/TrainingCommands.dll`. For
the invoke bundle, copy that DLL to
`../../Invoke Training Report.invokebutton/lib/TrainingCommands.dll`,
creating the `lib` directory if needed. The project references the host
API assemblies without copying them into the build output.

For the link lesson, the same built command must be loaded as a companion
add-in before the ribbon control is created. Verify that prerequisite in
the future disposable host. The source and build step provide no startup
or registration artifacts.

[Revit 2026.5 runtime](https://help.autodesk.com/cloudhelp/2026/ENU/RevitReleaseNotes/files/2026updates/RevitReleaseNotes_2026updates_2026_5_html.html) · [Revit external command API](https://help.autodesk.com/cloudhelp/2026/ENU/Revit-API-MainReference/files/html/ad99887e-db50-bf8f-e4e6-2fb86082b5fb.htm)
