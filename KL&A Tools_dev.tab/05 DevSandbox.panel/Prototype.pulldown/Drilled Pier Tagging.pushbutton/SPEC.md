# Drilled Pier Tagging

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Drilled Pier Tagging.pushbutton` |
| Tool ID | `devsandbox.drilled-pier-tagging` |
| Path aliases | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Drilled Pier Tagging.pushbutton`; `KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/Drilled Pier Tagging.pushbutton` |
| Version inputs | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Drilled Pier Tagging.pushbutton/bundle.yaml`; `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Drilled Pier Tagging.pushbutton/script.py`; `lib/drilled_pier_tagging/workbook.py`; `lib/drilled_pier_tagging/ordering.py`; `lib/excel_com.py`; `lib/GUI/SelectFromDict.py` |
| Maturity | Prototype |
| Tool version | `v0.0` |
| Status/origin | DevSandbox prototype; KL&A conversion of Dynamo `Drilled Pier Tagging_v1.01.0.dyn` (24_Drilled Pier Smart Schedule). |
| Maintainer | KL&A |
| Revit versions live-tested | None yet; live acceptance pending. |

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.14.2026 | Planned pyRevit conversion of the Drilled Pier Tagging Dynamo graph with preview, mismatch reporting, and one-transaction writes. | Development commit on `dev.drilled-pier-tagging`; pending next main delivery. |

## Purpose

Engineers size drilled piers in the KL&A "Foundation Concrete Drilled Pier"
spreadsheet from RAM SS, RAM Concept, or ETABS reactions. This command carries
those reactions into Revit so the `z_Drilled Pier Utilization QC` schedule and
pier tags fill in. It numbers each flagged pier (`dp_Analysis Map`) in the same
bottom-left, up-then-over order the analysis program uses, writes the
compression, tension, and shear loads from the matching spreadsheet row, and
places pier tags in a QC plan view.

## Workflow

1. Outside Revit (unchanged from the whitepaper): renumber foundations in the
   analysis program (RAM SS: Renumber Members; RAM Concept: default; ETABS:
   Auto Relabel All), fill the "Drilled Pier Dynamo Import" tab, and set
   `Import Loads from RAM SS` to No on piers that are not in the analysis model.
2. Click **Drilled Pier Tagging**. The command first checks for flagged piers
   and their writable `dp_` parameters and stops before any dialog if they are
   missing.
3. Pick the spreadsheet (`.xls`, `.xlsx`, `.xlsm`). The dialog opens in the
   last-used folder.
4. Choose the analysis program: **RAM SS / RAM Concept** or **ETABS**. The last
   choice is preselected.
5. Choose the tag view. The active plan view is preselected, else the last-used
   view; **(No tags - write parameters only)** skips tagging.
6. The workbook is read read-only. If the "Drilled Pier Dynamo Import" tab is
   not found (case and spacing ignored), the user picks the tab or cancels.
7. The output window shows a preview: column layout used, counts, piers with
   no row (map number, element link, X, Y), rows with no pier, refused rows,
   cells left unchanged, location warnings, and the tag plan. Nothing has been
   written yet.
8. Choose **Write to model**, **Change column tolerance** (re-runs the preview
   with the new tolerance), or **Cancel**.
9. One transaction writes the numbers, loads, and tags. The output window
   lists counts and every per-element failure.

## Inputs and prerequisites

- An open Revit 2024+ project with Structural Foundation family instances that
  have an `Import Loads from RAM SS` parameter (Yes/No checkbox on the instance
  or type; a text value of YES/Y/TRUE/1 is also accepted). Instances without
  that parameter are ignored, as in Dynamo.
- Flagged piers must have writable `dp_Analysis Map` (text), and
  `dp_Compression Load`, `dp_Tension Load`, `dp_Shear Load` (Number, kips)
  parameters. Shared parameters are found by GUID from
  `KLAA_SharedParameterFile.txt`, then by name.
- Microsoft Excel installed (read through `lib/excel_com.py`).
- Worksheet row 1 is the header. Loads are read by header names
  `dp_Compression Load`, `dp_Tension Load`, `dp_Shear Load`; when none of those
  headers exist the Dynamo columns C, E, and G are used. A `dp_Analysis Map`
  column, when present, keys each row; otherwise row position is the key
  (sheet row 2 = pier 1), as in Dynamo.
- A Structural Foundation Tag family must be loaded to place tags. Revit's
  default tag type for the category is used.

### Units

- Loads are kips as produced by the spreadsheet. Number parameters receive the
  value unchanged (Dynamo parity). If a family uses a Force parameter instead,
  the value is converted from kips to Revit internal units.
- The spreadsheet holds no pier coordinates, so no Excel-to-Revit coordinate
  conversion exists. Pier locations are each instance's insertion point in
  Revit internal coordinates (feet, project internal origin), the same values
  Dynamo's `Element.GetLocation` produced in an imperial project.
- The column tolerance is in feet. Default 0.001 ft equals the graph's
  `Math.Round(value, 3)`. Accepted range: greater than 0 to 1 ft.

## Outputs and effects

- `dp_Analysis Map` = "1", "2", ... on every flagged pier with a location.
- `dp_Compression Load`, `dp_Tension Load`, `dp_Shear Load` on piers with a
  matching row. A blank or Excel-error cell leaves that one parameter unchanged
  and is listed.
- Independent tags (category mode, with leader, horizontal, head at the left,
  mid-height of the pier's view bounding box) on piers with the import
  parameter that are visible in the chosen view and not already tagged there.
- Piers with no row keep their previous loads; flag = No piers keep their
  previous map number and loads.
- Remembered settings (pyRevit config): last folder, source, view, tolerance.
- No files are written; the workbook is closed without saving. Cancel at any
  dialog or at the preview leaves the model unchanged. An unexpected error
  rolls back the whole transaction.

## Dynamo parity

| Dynamo input or step | pyRevit equivalent | Status |
| --- | --- | --- |
| File Path input (default `.\Foundation Concrete Drilled Pier_Drilled Pier Script.xls`) | File picker remembering the last folder | Improved |
| `RAM = TRUE, ETABS = FALSE` boolean | Explicit source dialog, last choice remembered | Improved |
| Views input (`FOUNDATION QC`) | Plan view dialog defaulting to the active plan, or no tags | Improved |
| `Data.ImportExcel` x3 on sheet "Drilled Pier Dynamo Import", header row dropped | One read-only Excel COM read; header row used to find columns | Improved |
| Fixed columns 2, 4, 6 (C, E, G) for compression, tension, shear | Header names first; C/E/G fallback; partial headers refused | Improved |
| Row N after the header -> pier N (shortest list wins) | Same pairing; `dp_Analysis Map` column used as the key when present; mismatches previewed and listed | Improved |
| All Structural Foundations filtered by `Import Loads from RAM SS` == "YES" | Same filter, reading a Yes/No checkbox or YES text | Same |
| `Element.GetLocation`, round X and Y to 3 places | Insertion point quantized by an explicit tolerance (default 0.001 ft, half-up) | Same (explicit) |
| Sort by X, group by X, sort each group by Y (RAM branch) | Sort by (X bucket, Y bucket, ElementId) | Same |
| ETABS branch: Y sort applied at list level 1, so no Y sort | Sort by (X bucket, ElementId); multi-pier columns flagged in the preview | Same (flagged) |
| Range 1..count -> `dp_Analysis Map` written by both branches, then again by the If output | Written once, from the chosen source order | Improved (removes a race between branches) |
| `List.IndexOf` on rounded points (coincident piers collapse onto one element) | Each pier numbered once; coincident piers reported | Improved |
| `Element.SetParameterByName` for the three loads | Direct parameter writes by GUID/name inside one transaction, failures listed | Improved |
| `Tag.ByElement` (leader, horizontal, Left/Middle) on every Structural Foundation | Category tag with leader, horizontal, left/middle head, on drilled piers visible in the view, skipping piers already tagged | Changed: tags only elements with the import parameter (avoids tagging footings with a pier tag) and never duplicates a tag |
| Usage tracker Python node writing `J:\...\Dynamo User Log.csv` | Not reproduced | Dropped: shared-drive logging is outside the command's purpose; pyRevit has its own usage logging |
| Older `Drilled Pier Smart Schedule_old.dyn`: map number by collector order; copy sheet column B to a `TESTING` parameter | Not reproduced | Dropped: superseded by the location order and the current sheet; `TESTING` was a placeholder |

## Resilience improvements

- Prerequisites (flagged piers, writable parameters, tag family) are checked
  before any change; missing parameters are listed per element.
- Matched/unmatched counts and coordinates are shown before writing; the user
  confirms.
- Excel error cells (#N/A and others), text, and blanks never become zero; they
  are listed and the parameter is left unchanged.
- Duplicate `dp_Analysis Map` keys refuse every copy instead of writing one at
  random.
- Location warnings: coincident piers, adjacent pier columns less than 6 in
  apart (likely misaligned piers that shift the numbering), and ETABS columns
  ordered by creation order.
- One transaction; per-element failures reported; unexpected errors roll back.
- Excel always quits, without saving, even on failure.
- ElementId values read through `Value` (Revit 2026) or `IntegerValue`.

## Limits

- The pairing is only as correct as the analysis program's numbering; the
  command cannot see analysis coordinates. Review the location warnings and
  compare the map with the analysis model.
- Order uses Revit internal X/Y. If the analysis model is rotated relative to
  the Revit internal axes, "bottom-left" differs and the numbering will not
  match.
- The ETABS rule reproduces the graph exactly (no Y sort within a column),
  which may not match ETABS Auto Relabel; see open questions.
- Piers without an insertion point (for example face-hosted or in-place) are
  skipped and listed.
- Tags use the category's default tag type and a fixed head position; the
  user may need to tidy them.

## Acceptance criteria

1. With no foundation instance flagged Yes, the command stops with a message
   before any dialog and the model is unchanged.
2. A flagged pier missing a `dp_` load or map parameter stops the command
   before any dialog, listing the element and parameter.
3. Cancelling the file, source, view, tab, or preview dialog leaves the model
   unchanged (no transaction in Undo history).
4. RAM: piers at (0,0), (0,13.5), (0,47.5), (20,0), (20,13.5) ft receive map
   numbers 1-5 in that order regardless of ElementId order.
5. ETABS: within one X column, piers are numbered in ascending ElementId order.
6. Two piers whose X differs by less than the tolerance are in one column; a
   pier 0.004 ft off a column starts its own column at 0.001 ft and joins it at
   0.01 ft.
7. Worksheet row with `dp_Analysis Map` = N writes its three loads to the pier
   numbered N; without that column, sheet row N+1 writes to pier N.
8. A row whose map number exceeds the pier count and has non-zero loads is
   listed as "rows with no pier"; all-zero rows are counted only.
9. A pier with no row is listed with map number, element link, and X/Y in
   feet, and its loads are not changed.
10. A #N/A load cell leaves that parameter unchanged and is listed under
    "cells left unchanged".
11. Two rows sharing a map number are both refused and listed.
12. Coincident piers and adjacent columns closer than 6 in appear under
    location warnings with element links.
13. Rerunning in the same view places no duplicate tags.
14. With no Structural Foundation Tag loaded, parameters are still written and
    the preview states that tags are skipped.
15. The workbook file is unmodified and no Excel process remains after the run,
    including after a read failure.

Automated tests (`tests/drilled_pier_tagging_test.py`) cover criteria 4-12 at
the helper level. Criteria 1-3 and 13-15 need live Revit and Excel.

## Live Revit acceptance checklist

Pending; nobody has run this in Revit yet.

- [ ] Revit 2024, 2025, and 2026: run on `Drilled Pier Testing_R24.rvt` with
      the `_KLAA_24SE` family and a sheet built from the current spreadsheet.
- [ ] Confirm the flag reads correctly from the family's Yes/No parameter.
- [ ] Compare map numbers with the RAM SS/Concept numbering on a real project.
- [ ] Run once in ETABS mode on a project relabelled in ETABS.
- [ ] Verify tags use the expected tag family and the leader looks right.
- [ ] Verify the QC schedule utilization values update.
- [ ] Verify Excel closes (Task Manager) after success, cancel at the tab
      dialog, and a locked/corrupt workbook.
- [ ] Verify Undo removes the whole run in one step.

## Open questions for the owner

1. ETABS order: the graph's level-1 setting means no Y sort within a column,
   so ETABS piers in one column follow Revit creation order. Is that intended,
   or should ETABS sort by Y like RAM (or Y then X, matching Auto Relabel)?
   Kept as the graph behaves for now, with a preview warning.
2. The task note said RAM/ETABS changes the Excel column layout; the graph only
   changes the ordering. Confirm no separate ETABS sheet layout exists.
3. Should tags also go on non-pier structural foundations, as `Tag.ByElement`
   did? The prototype tags only elements with the import parameter.
4. Should piers with no matching row have their old loads cleared rather than
   left unchanged?
5. Should the shared-drive Dynamo usage log be reproduced?
6. Please supply the current "Drilled Pier Script" sheet (not in the source
   folder) to confirm its headers and columns C/E/G.
7. Should map numbering be limited to piers visible in the chosen view (for
   multi-building models)? The graph numbered all flagged piers in the model.

## Backlog

- Optional cross-check against the "RAM Concept Imports" tab locations (after
  user-supplied origin offset and rotation) to catch numbering mismatches.
- Tag type picker and configurable head offset.
- Scope option: number only piers in the chosen view or a selection.
- Live Revit acceptance (checklist above).
