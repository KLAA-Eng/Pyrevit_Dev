# FSP-002 feasibility spike: Revit 2024 to 2027

- Date: 2026-12-30 (runs from 2026-12-24 to 2026-12-30).
- Plan task: FSP-002 in the [Family Studio Python rebuild plan](../../../plans/family-studio-python-rebuild.md).
- Decision: [Family Studio Python rebuild decision](../../family-studio-python-rebuild-decision.md).
- Branch baseline: `dev.family-studio` at `bc4aaa9` (local).
- Roles: the repository owner ran every test in Revit. The AI assistant built
  the spike buttons and checked the JSON result logs after each run.
- Outcome: **Passed in all four required Revit versions.** Nothing blocks
  FSP-006.

## What was tested

The spike was a private pyRevit extension kept outside the repository, as the
plan directs. It had six buttons, and each one wrote a JSON result log. The
spike code and the logs are not committed. This record is the committed
evidence.

| Test | Purpose |
| --- | --- |
| 01 Environment | Read a file's saved Revit version with `BasicFileInfo.Extract` before opening it, and apply the plan's version rule (match, older, newer). |
| 02 Scan library | Open a library `.rvt` in the background, then list its views, schedules, sheets, and families. |
| 03 Preview | Render a single preview: an image for drafting views, legends, and sheets, and table data for schedules. Read family details. |
| 04 Copy items | Copy drafting views, legends, schedules, and sheets into the active model in one undo step. Handle name clashes and duplicate types, then close the view tabs the import opened. |
| 05 Family | Load an `.rfa` with its type catalog, pick types, reuse types already in the project, show the reload and duplicate-type prompts, and place an instance. |
| 06 Modeless window | Use a modeless window to drive model changes through `ExternalEvent`. Confirm that a direct write from the window is refused. |

Fixtures came from a full desktop copy of the office library, which stays out
of Git:

- one library container `.rvt` saved in each Revit version from 2020 to 2027,
  holding 515 drafting views, 5 legends, 83 schedules, 109 sheets, and 354
  families (mostly detail items);
- standard structural steel shape families with their type catalogs (283 types
  and 19 columns for the wide-flange catalog);
- an edited copy of one shape family, saved under a different file name.

## Environment

| Revit | Build | Runtime that pyRevit reports |
| --- | --- | --- |
| 2024.3.6 | 24.3.60.12 | .NET Framework 4.8 |
| 2025.5.1 | 25.5.10.17 | .NET 10.0.16 |
| 2026.5.1 | 26.5.10.38 | .NET 10.0.16 |
| 2027.4 | 27.4.0.31 | as installed |

All four versions ran pyRevit 6.5.3.26176 with the IronPython 2.7.12 engine.
Revit 2024 and 2026 were also tested on their earlier builds (24.3.50.51 and
26.4.20.9) and passed the same tests. The 2024, 2025, and 2026 updates' release
notes list no API changes, and the re-runs found no differences in behavior.

Revit 2025.5.1 reports the .NET 10 runtime, the same as 2026.5.1. Every test
passed on it. The IronPython engine does not depend on a specific runtime
version.

## Results

All runs on the final builds finished with no logged errors.

| Test | 2024.3.6 | 2025.5.1 | 2026.5.1 | 2027.4 |
| --- | --- | --- | --- | --- |
| 01 Environment | Pass | Pass | Pass | Pass |
| 02 Scan library | Pass | Pass | Pass (26.4) | Pass |
| 03 Preview | Pass | Pass | Pass | Pass |
| 04 Copy items | Pass | Pass | Pass | Pass |
| 05 Family | Pass | Pass | Pass | Pass |
| 06 Modeless window | Pass | Pass | Pass | Pass |

On 2026.5.1, test 02 was run only against an older library, which the user
cancelled at the version prompt. The full scan passed on 26.4.20.9, and the
background open and listing were exercised again on 2026.5.1 by tests 03
and 04.

### Timing on a local copy of the library

| Step | 2024 | 2025 | 2026 | 2027 |
| --- | --- | --- | --- | --- |
| Read the saved version (`BasicFileInfo.Extract`) | under 0.04 s | under 0.01 s | under 0.01 s | under 0.06 s |
| Background open of a matching library | 3.6–3.8 s | 3.7–5.5 s | 3.6–5.0 s (one 11.4 s outlier on 26.4) | 9.0–10.1 s |
| List views and families | 0.08 s | 0.06 s | under 0.1 s | 0.16 s |
| Preview image: drafting view or legend | 0.14–0.20 s | 0.13–0.22 s | 0.20–0.22 s | 0.18–0.64 s |
| Preview image: sheet | 2.1 s | 2.1 s | 1.7 s | 4.2 s |
| Schedule table read | 1.4 s | 0.9 s | 0.9 s | not timed |
| `ExternalEvent`, from raise to execute | 0.008 s | 0.011 s | 0.007 s | 0.056 s |

The background open in Revit 2027 took about twice as long as in earlier
versions. FSP-010 should re-time it against the shared server.

The family load times in the logs include the time a reload prompt was open
on screen, so they are not counted as API timings.

## Findings

The transfer and family techniques proven here are recorded once, as
techniques (1) to (12) in plan task FSP-006, and the active-view placement
check is recorded in FSP-007. The points below are the evidence behind them,
along with findings that apply to every version.

1. **Version reading.** `BasicFileInfo` has no `SavedInVersion` member in any
   tested version. Use `Format` with `IsSavedInCurrentVersion` and
   `IsSavedInLaterVersion`. Every version applied the plan's rule correctly:
   newer files were blocked, older files asked Continue or Cancel, and
   matching files opened.
2. **Older library files.** Opening an older file runs an upgrade, and the
   upgrade's warnings dialog stops the script until it is dismissed. FSP-006
   must handle failures and warnings automatically during background opens.
3. **Copying.** Each version copied all four kinds of item with no missing
   elements and no Revit failure errors. Sheets were rebuilt with their views,
   schedules, and viewports placed as in the library. The tab closer closed
   every imported tab by the second idle tick.
4. **`ElementId.IntegerValue`** is removed in Revit 2026 and 2027. Use
   `ElementId.Value`.
5. **Family identity.** Revit identifies an already-loaded family by its name,
   which comes from the file name, within a category. In Revit 2026, a
   load-then-roll-back attempt returned a temporary element rather than the
   existing family, so matching by name and category replaced it.
6. **Reload prompt.** The "Family Already Exists" prompt (overwrite version,
   overwrite version and parameter values, or Cancel) appeared only when the
   definitions differed. Cancel stopped the whole operation and overwrite
   loaded the picked types, in Revit 2024, 2026, and 2027. In 2025 the
   overwrite path was exercised; a later Cancel attempt did not raise the
   prompt because the definitions already matched after the overwrite.
7. **Types in another family.** When a picked type already existed in another
   same-category family loaded from a differently named file, the prompt
   (Use existing, Load anyway, or Cancel) behaved correctly in every version.
   Use existing reused the type without reloading.
8. **Modeless window.** `ExternalEvent` changes worked in every version, and a
   direct write from the window was refused with "Starting a transaction from
   an external application running outside of API context is not allowed."
9. **pyRevit details.** `System.Data` must be referenced explicitly with
   `clr.AddReference`. A `TaskDialog` title is prefixed with "PyRevitLoader - ".
10. **Shared library under IronPython.** The spike imported
    `lib/family_studio/naming.py` and `lib/family_studio/type_catalog.py` from
    the repository inside Revit in all four versions. The other FSP-003
    modules (`models`, `catalog`, `user_store`) were not exercised in Revit;
    their IronPython import check remains with FSP-006.

## Carried forward

- FSP-006: automatic handling of failures and warnings during background
  opens (finding 2), and the IronPython check of the remaining FSP-003
  modules (finding 10).
- FSP-010: re-time library access against the shared server over a direct
  connection and over VPN, with particular attention to Revit 2027
  (timing table).
- This record contains no screenshots. Spike logs stay on the owner's
  workstation.
