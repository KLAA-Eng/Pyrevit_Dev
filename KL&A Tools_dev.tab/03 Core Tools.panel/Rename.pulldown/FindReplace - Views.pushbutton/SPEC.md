# FindReplace - Views

| Field | Value |
| --- | --- |
| Tool ID | `core.rename.findreplace-views` |
| Former prototype Tool ID | `devsandbox.findreplace-views-proto` |
| Tool version | `v1.1` |
| Status | Unreleased. Live Revit acceptance pending. |
| Status/origin | KL&A-maintained Core command promoted from an EFTools-derived DevSandbox prototype. |
| Latest main delivery | 0.0.11 |
| Path aliases | Core release layout: `KL&A Tools.tab/03 Core Tools.panel/Rename.pulldown/FindReplace - Views.pushbutton`; current `KL&A Tools_dev.tab/03 Core Tools.panel/Rename.pulldown/FindReplace - Views.pushbutton`; former prototype: `KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/FindReplace - Views-proto.pushbutton`, `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/FindReplace - Views-proto.pushbutton` |
| Version inputs | Core `bundle.yaml`, `script.py`, `Script.xaml`, and icons. Shared selection and transactions in `lib/Snippets/_selection.py`, `lib/Snippets/_variables.py`, and `lib/Snippets/_context_manager.py`. Shared dialogs and styles in `lib/Renaming/BaseClass_FindReplace.py`, `lib/GUI/SelectFromDict.py`, and `lib/GUI/Resources/WPF_styles.xaml`. |

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| v1.2.EFTools | 0.0.0.beta | 07.16.2026 | Unchanged EFTools 1.2 Core command entered the first mainline delivery. | Upstream header; `484924b`; import `6a46157` |
| v1.2.EFTools | 0.0.5.beta | 08.20.2026 | The parallel DevSandbox prototype first delivered the unchanged EFTools 1.2 behavior. | `8cd45f8` |
| v0.0 | 0.0.6beta | 09.15.2026 | The prototype first delivered KL&A-local WPF/resource and case-button changes; the Core command stayed at v1.2.EFTools. | `300f8d4` |
| v1.0 | 0.0.11 | 10.12.2026 | Promote the prototype to the existing Core button with exact-value batch rename, case conversion, unchecked ID-free picker, and in-dialog outcomes. The prototype's planned v0.1 work is included in this delivery. | `6444c8d` and main delivery `ea6219c`. |
| v1.1 | Unreleased | 12.17.2026 | Restore EF Tools selection and rename behavior, retain the case buttons, and remove the legacy element ID dependency. | Pending main delivery. |

This is one chronological history for the surviving Core identity and its
retired prototype path. The prototype's `v0.1` was planned on `dev` but was
never a separate main delivery; its changes are included in Core `v1.0`.

Versions reconstruct meaningful main-release deliveries. Intermediate dev work
is grouped into its delivered snapshot; meaningful changes absent from current
main are planned and explicitly Unreleased. Dates use MM.DD.YYYY.

## Purpose

Rename selected Revit views with case-sensitive Find/Replace, Prefix, and Suffix,
or convert view names with direct Uppercase and Lowercase buttons.

## Behavior

The command uses the EF Tools view selection helper. Project Browser
preselection uses the EF Tools view types. With no eligible preselection, the
unchecked picker lists views from the Views category, including templates.
Picker entries are keyed by name, so equal names share one entry.

Each click works from the current names of the originally selected views.
Rename applies case-sensitive Find/Replace, then Prefix and Suffix. A blank
Find with nonempty Replace inserts the replacement at both ends and between
characters, as in EF Tools. Empty and unchanged results are skipped. Uppercase
and Lowercase convert the full name independently of the Rename fields.

Each click uses one Revit transaction. Per-view exceptions are printed to the
pyRevit output, and the command attempts the remaining views in selection
order. The dialog stays open for another action until the user closes it.

## Validation boundary

Host-independent tests exercise the rename and case buttons with Revit
stand-ins. Live acceptance remains pending for the Project Browser and picker,
template and duplicate names, workshared views, reruns, and Undo. Include the
reported `Dependent 4` to `AREA C` rename in Revit 2026.

## Implementation inventory

- Entry point: `script.py`
- Selection and WPF: local `script.py` and `Script.xaml`, with `BaseRenaming` and shared WPF styles.
- View selection and Revit transactions use the shared helpers in `lib/Snippets/`.
- Bundled external assets: None.

## GUI and interaction

The local XAML uses shared KLCode brushes, wordmark, header, action buttons, and
footer styles. The Rename, Uppercase, and Lowercase buttons act immediately.
Per-view rename errors appear in the pyRevit output.

## Current execution logic

`script.py` transforms and assigns `View.Name` inside `ef_Transaction`.
Each target uses `try_except` so a failed assignment can be logged and the
remaining targets can run. Rename and both case actions use the same loop.

## Model and external effects

Each action changes `View.Name` for eligible selected views, including selected
templates. The footer links open external forms when clicked.
