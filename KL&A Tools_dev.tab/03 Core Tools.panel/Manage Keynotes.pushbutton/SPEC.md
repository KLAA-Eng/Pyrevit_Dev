# Manage Keynotes

| Field | Value |
| --- | --- |
| Tool ID | `core.manage-keynotes` |
| Path aliases | `KL&A Tools_dev.tab/03 Core Tools.panel/Manage Keynotes.pushbutton` (development), `KL&A Tools.tab/03 Core Tools.panel/Manage Keynotes.pushbutton` (release) |
| Version inputs | `bundle.yaml`, `script.py`, `kla_keynotesdb.py`, and the bundled XAML windows and resource dictionaries |
| Tool version | `v1.0` |
| Status/origin | KL&A-maintained Core Tools command based on pyRevit 7.0, included in 0.0.14 beta |

## Purpose and workflow

Open a Revit project and choose **Core Tools → Manage Keynotes** to browse,
search, and edit the keynote hierarchy. The manager can place and find keynote
tags, import keynote records, export a keynote text file, and reload the
project's linked keynote table. Shift-click resets the manager's window layout.

When a model needs a keynote file, the manager can prompt for a file to link.
It may also ask to convert an existing plain keynote file. Confirming conversion
rewrites that file with database metadata that Revit ignores when loading
keynotes. The manager backs up the original in pyRevit's data folder before
converting. Editing a shared keynote file affects other projects that use it.

## Inputs and effects

- An active Revit project and a Windows-accessible keynote text file on a local
  drive or a shared network location. Write access to the file and its folder
  is needed to edit the file and manage the write lock.
- KL&A's deployment baseline is pyRevit `6.5.3.26176` with IronPython and the
  persistent engine enabled. The source snapshot is pyRevit `7.0.0.26278+2233`.
  The command uses pyRevit's `natsort`, `DeffrelDB`, document-event utilities,
  and Desktop Connector interop.
  The KL&A copy provides its own command, database helper, and WPF assets and
  can be loaded with the bundled `pyRevitTools` extension disabled.
- File edits go to the linked text file. File selection and reload can update
  the model's keynote reference or table, and placing a tag changes the model.

## Source and integration

The GPLv3 source is pyRevit's `Keynotes.pushbutton` at
[`ccc49398b26fece01eb16ac3c773070c86d9becc`](https://github.com/pyrevitlabs/pyRevit/commit/ccc49398b26fece01eb16ac3c773070c86d9becc),
tag `v7.0.0.26278+2233`. Original author Ehsan Iran-Nejad and maintainer and UI
author Tay Othman are credited in the ribbon bundle. See the repository's
[GPLv3 license](../../../LICENSE.md).

On 2026-12-04, KL&A added local ribbon metadata and reserved separate module,
window, and backup names for the KL&A copy. The two ribbons can then load
their own manager and store their own backups.
The UI event guard uses `functools.wraps` to preserve handler names and
documentation under the repository's command metadata rules. The bundle loads
a light fallback palette and WPF styles before parsing its three windows.
Newer pyRevit versions supply their own theme resources at higher precedence.
All three windows ship English (`en_us`) resource dictionaries. pyRevit uses
these dictionaries when its configured locale has no matching resource file.
The keynote file format and editing workflow are upstream behavior.

## Validation

The development metadata check and 15 metadata tests passed in a clean
fixture. Both Python files compiled with pyRevit's IronPython 2.7.12 engine.
All three windows loaded via IronPython WPF outside Revit with the fallback
and with the pyRevit 7.0 theme dictionary and simulated host palette. The host
style and foreground kept priority when supplied.
An isolated smoke test used the bundled helper and real DeffrelDB to import a
legacy text fixture, edit a record, observe and release its lock across two
local database connections, and verify the persisted text and UTF-16 export.
Revit-specific APIs were stubbed for that smoke test.

Live first-release acceptance on pyRevit `6.5.3.26176` is pending for local
files and shared network files. Use disposable Revit and keynote copies to
verify ribbon launch, all three windows, legacy conversion and backup, editing
and reloading, tag placement, and lock handling across two Revit sessions.
Confirm that the KL&A command reopens its own window when the upstream command
is also available. Autodesk Construction Cloud through Desktop Connector is
outside first-release acceptance.

The inherited backup naming uses the source file's basename within the KL&A
manager. Converting two files with the same basename can replace the earlier
conversion backup.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v1.0` | `0.0.14` | 12.04.2026 | Bring Manage Keynotes to the KL&A Core Tools ribbon with fallback styling for pyRevit 6.5.3.26176. | Upstream `ccc49398b26fece01eb16ac3c773070c86d9becc`; [PR #27](https://github.com/KLAA-Eng/Pyrevit_Dev/pull/27) merged as `7956500`. |
