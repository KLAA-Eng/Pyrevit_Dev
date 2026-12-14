# Import RISA Beam Data

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Import RISA Beam Data.pushbutton` |
| Tool ID | `devsandbox.import-risa-beam-data` |
| Path aliases | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Import RISA Beam Data.pushbutton`; `KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/Import RISA Beam Data.pushbutton` |
| Version inputs | `bundle.yaml`; `script.py`; `RisaImportDialog.xaml`; `lib/risa_beam_import/rows.py`; `lib/risa_beam_import/matching.py`; `lib/risa_beam_import/highlight.py`; `lib/excel_com.py`; `lib/GUI/WPF_Base.py`; `lib/GUI/Resources/WPF_styles.xaml` |
| Maturity | Prototype |
| Tool version | `v0.0` |
| Status/origin | DevSandbox prototype; KL&A conversion of Dynamo `x_Import Beam Data from RISA(Prelim)_v0.01.0.dyn` (a preliminary graph). |
| Maintainer | KL&A |
| Revit versions live-tested | None yet; live acceptance pending. |

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.14.2026 | Planned first DevSandbox conversion of the preliminary RISA beam import graph with one settings dialog, up-front validation, unmatched reporting and replace-on-rerun highlights. | Branch `dev.risa-beam-import`; pending next main delivery. |

## Purpose

RISA's A-beam design spreadsheet produces a "Detail Export" table: one row per
beam with its mark, shape, studs, camber, end reactions, end torsion
reactions and a design-category (D/C) flag. Engineers need that data on the
Revit framing so tags can show it on the framing plan (the target is the
"Level 6 Plan - Option 1" end-goal sheet), and they need the flagged beams
visually called out for review. This command performs that transfer in one
run.

## Workflow

1. Click **Import RISA Beam Data**. One dialog opens with every setting,
   prefilled from the user's last run or, the first time, from the Dynamo
   graph defaults.
2. Choose the workbook (Browse), worksheet name (default `Detail Export`) and
   header rows to skip (default `2`).
3. Choose the structural framing family (default `A-Shape_KLAA_22SE`). Leave
   **Also update beams of other framing families** off unless beams of
   another family should be converted to the chosen family's types.
4. Choose the beam tag family (default `Structural_Framing_KLAA_24Tag`), the
   filled region type (default `Solid Grey 168 (transparent)`) and any number
   of plan views (defaults: views named `LEVEL 6` and `LEVEL 7`). With no
   views checked the run writes parameters only.
5. Adjust the DC1-DC6 colors if needed (hex text or the **...** color
   picker; **Reset Colors to Defaults** restores the graph's colors).
6. Click **Import**. Problems are listed in the dialog, which stays open until
   they are fixed.
7. The command reads the workbook, matches beams and validates parameters,
   then shows a Yes/No summary. Choose **Yes** to apply.
8. Review the pyRevit output report.

## Inputs and prerequisites

- An open Revit project (not a family document).
- Microsoft Excel installed (the workbook is read through `lib/excel_com.py`,
  hidden, read-only, links not updated, macros force-disabled).
- Worksheet columns in fixed positions, matching the graph: A mark, B shape,
  C studs, D camber (in), E left reaction (k), F right reaction (k), G left
  torsion (k-ft), H right torsion (k-ft), I D/C flag (for example `DC3`).
  Column positions are counted from cell A1 even if the used range starts
  later.
- The framing family must contain types named like the shape column (for
  example `A12x108`).
- Every matched beam must have these writable instance parameters: `Number of
  studs`, `Camber Size`, `Start Reaction - Total`, `End Reaction - Total`,
  `Axial Start Reaction`, `Axial End Reaction`, `Comments`.

## Outputs and effects

All changes happen in one Revit transaction named `Import RISA Beam Data`
(one undo step). A fatal error rolls everything back.

- **Beam type**: each matched beam is changed to the framing-family type whose
  name equals its row's shape (exact, then case-insensitive). Shapes with no
  type are reported and that beam's type is left unchanged.
- **Parameters** (written according to each parameter's storage type):

  | Column | Parameter | Text parameter | Number parameter |
  | --- | --- | --- | --- |
  | Studs | Number of studs | blank for 0, else whole number | integer/number; blank written as 0 |
  | Camber | Camber Size | `1 1/2`, `3/4`, `2`; blank for 0 | inches converted to internal units |
  | Left rxn | Start Reaction - Total | compact number, e.g. `69` | kips |
  | Right rxn | End Reaction - Total | compact number | kips |
  | Left tors | Axial Start Reaction | compact number, e.g. `10.2` | kip-ft, else kips |
  | Right tors | Axial End Reaction | compact number | kip-ft, else kips |
  | D/C flag | Comments | flag text; blank clears Comments | not supported (reported) |

  A blank number leaves a numeric parameter unchanged. If a numeric
  parameter's spec accepts none of the listed units, the value is interpreted
  in that parameter's project display unit and a warning is reported.
- **Highlights** (only when views are checked): in each checked view the
  command first deletes filled regions this tool created earlier (their
  Comments start with `KLA-RISA-DC`), then, for each tag of the chosen tag
  family whose tagged beam's Comments contains `DC<n>`, draws a filled region
  of the chosen type over the tag's extents, sets its Comments to
  `KLA-RISA-DC DC<n> <beam mark>`, overrides it in that view with a solid fill
  and line color for that category, and sends the new regions to the back of
  the view's detail draw order.
- **Saved settings**: the dialog choices are saved in the user's pyRevit
  configuration.
- **Not changed**: the workbook, beams whose Mark is not in the spreadsheet,
  beams of other families (unless the option is on), filled regions not
  created by this tool, and views that are not checked.

## Re-run behaviour (idempotency)

- Parameter writes and type changes set absolute values, so running twice with
  the same workbook gives the same result.
- Highlights are tracked by the `KLA-RISA-DC` Comments marker on each filled
  region. A re-run deletes every marked region in the checked views and
  recreates the current set, so highlights never stack and beams whose D/C flag
  was removed lose their highlight. A region whose Comments cannot be written
  is deleted immediately rather than kept unmarked. Marked regions in views
  that are not checked are left alone.
- Users must not type the marker into Comments of their own filled regions.

## Dynamo parity

| Dynamo input or step | pyRevit equivalent | Status | Reason |
| --- | --- | --- | --- |
| `Exel File Path` file input | Workbook text box with Browse | Improved | Validated before Excel starts; remembered per user. |
| `Excel Sheet Name` = `Detail Export` | Worksheet name, same default | Improved | Case-insensitive; a missing sheet lists the available sheets. |
| `Rows to Remove from Excel` = 2 | Header rows to skip, same default | Improved | Checks the last header row against expected column names and warns on mismatch. |
| `Data.ImportExcel` (read as values, Excel hidden) | `lib/excel_com.py`, read-only, hidden | Same | Uses the repository's Excel COM layer; workbook always closed. |
| Fixed column indexes 0-8 | `risa_beam_import.rows.COLUMN_FIELDS` | Same | Short rows (no D/C column) are allowed. |
| All structural framing; Mark text, first space token | Framing of the chosen family; first token on both sides | Changed | Graph changed any framing family's beam to the A-shape type; now opt-in. Spreadsheet marks such as `B1 (4)` also match `B1`. |
| `List.IndexOf` mark match | `match_beams` | Improved | Graph's `-1` index silently applied the last row to unmatched beams; unmatched beams are now left unchanged and reported, as are unused rows and duplicate marks (first row wins, as in the graph). |
| `Framing Family` = `A-Shape_KLAA_22SE`; Family.Types by shape; set `Type` | Framing family combo; `ChangeTypeId` | Improved | Missing shapes reported instead of applying the last type; inactive types activated. |
| Set `Number of studs` (blank for null/0) | Same parameter | Same | Integer parameters receive the number. |
| Camber string surgery (`Remove(7,-4)`, `.25`->` 1/4` replacements, strip `0 `) | `format_camber` | Improved | Same output for quarter values; the graph's `0 ` strip corrupted `10 1/4` and its fixed character slicing assumed one-digit inches. Non-quarter values are rounded and reported. |
| Set reactions and torsions to start/end reaction and axial parameters | Same parameters | Same | Unit conversion made explicit (kips, kip-ft) for numeric parameters. |
| Set `Comments` = D/C flag | Same | Same | Overwrites existing beam Comments, as the graph did. |
| `Filled Region View 1/2` (`LEVEL 6`, `LEVEL 7`) | Multi-select plan views | Improved | Any number of plan views; zero means parameters only. |
| `Beam Tag Family to Provide Color` filter by tag family | Tag family combo | Same | |
| Tagged element Comments contains `DC`; `String.GetNumber` - 1 indexes the color list | `parse_category` / `color_for` | Improved | Out-of-range categories (for example `DC7`) are reported instead of failing or wrapping. |
| Tag bounding box -> rectangle -> `FilledRegion.ByCurves` in the tag owner view | Tag extents in the view -> `FilledRegion.Create` | Improved | Degenerate or missing extents reported; regions sent to back. |
| `Filled Region Type` = `Solid Grey 168 (transparent)` | Region type combo | Same | |
| `DC1`-`DC6` color inputs; `OverrideColorInView` | Six hex/picker colors; solid surface pattern color and line color override per view | Same | Defaults are the graph's six colors. |
| Re-running Dynamo | Marker-based replace | Improved | Graph stacked duplicate regions on every run. |
| Usage tracker Python node (writes a CSV on `J:\`) | None | Dropped | Hard-coded network logging is outside the command's purpose; pyRevit has its own usage logging. |
| archi-lab `Tags.OwnerView`, spring nodes | Direct Revit API | Changed | No package dependencies. |

## Resilience improvements

- All settings validated in the dialog before Excel or the model is touched.
- Excel is opened read-only with macros disabled and is always closed.
- Blocking checks before any write: workbook/sheet readable, at least one data
  row, at least one matched beam, all target parameters present and writable
  on every matched beam.
- Yes/No confirmation with counts before the transaction.
- Per-beam and per-tag failures are collected and reported; a fatal error
  rolls back the single transaction.
- Non-numeric cells become blank with a row note; rows with data but no mark
  are reported.
- ElementId handling works in Revit 2024 through 2026+ (`Value`, falling back
  to `IntegerValue`).

## Limits

- Fixed column layout; header text is only a warning check.
- Excel error cells (`#N/A`) arrive from COM as numbers and are not detected.
- Only local (non-linked) beams and tags; only plan views.
- Highlights use the tag's axis-aligned extents in model coordinates; on a
  rotated view the rectangle is not aligned with the tag text.
- Highlight curves are placed at the view origin elevation; this needs live
  confirmation on plan views whose level is not at elevation 0.
- Parameter names are fixed to the graph's names.

## Acceptance criteria

1. Given the sample `Detail Export` sheet with defaults, every A-shape beam
   whose Mark equals a column A value receives that row's type and seven
   parameter values; the report's "Beams updated" equals the matched count.
2. A beam whose Mark is not in the sheet keeps its type and parameter values
   and is listed under "Beams without spreadsheet data".
3. A sheet row whose mark matches no candidate beam is listed under
   "Spreadsheet rows not applied" with its row number.
4. A shape with no family type is reported, and that beam's type is unchanged
   while its parameters are still written.
5. Camber `1.5` is written as `1 1/2`, `0.75` as `3/4`, `0` as blank to a text
   `Camber Size` parameter.
6. If any target parameter is missing or read-only on a matched beam, the
   command stops before the confirmation with the parameter names, and the
   model is unchanged.
7. With LEVEL 6 and LEVEL 7 checked, each tag of the chosen tag family on a
   beam whose Comments is `DC1`..`DC6` gets exactly one filled region of the
   chosen type, colored with that category's color in that view.
8. Running the command twice with the same inputs leaves exactly one tool
   region per qualifying tag per checked view (no duplicates); clearing a D/C
   flag and re-running removes that beam's region.
9. Filled regions not created by this tool are never deleted.
10. Cancelling the dialog or answering No to the confirmation makes no model
    change and starts no transaction.
11. Invalid dialog input (missing file, non-numeric header rows, bad color
    hex, views checked without tag family/region type) is listed in the
    dialog, which stays open.
12. One undo step reverts the whole import.

## Live Revit acceptance checklist

Live acceptance is pending; nobody has run this command in Revit yet.

- [ ] Revit 2024: dialog opens, styles load, color picker works, settings are
      remembered.
- [ ] Revit 2025/2026: Excel COM read of the sample workbook (raw COM wrapper
      path).
- [ ] Criteria 1-12 on a copy of the AISC A-Beam study model with
      `A-Beam Spreadsheet Study 251023.xlsx`.
- [ ] Highlights land on the tags in plan views at non-zero level elevations.
- [ ] Parameter storage types of the KL&A A-shape family confirmed and units
      look right in tags (reaction `K`, torsion `K*ft`, camber `c=`).
- [ ] Send-to-back keeps tags and beam linework readable.

## Open questions for the owner

1. The graph is preliminary. Is the target workflow exactly what it does, or
   should more of the end-goal sheet be automated (for example the reaction
   and torsion annotations)?
2. Should matching include beams of every framing family (the graph's
   behaviour, which converts them to A-shape types) or only the chosen family
   (current default, with an opt-in check box)?
3. Torsion values go to `Axial Start/End Reaction` in the graph. Is that the
   intended target, or should they go to torsion/moment parameters?
4. `Camber Size` text: the graph writes `1 1/4`, but the end-goal sheet shows
   `c=1.25"`. Which format should the parameter hold, and what should happen
   for non-quarter camber values (currently rounded to the nearest 1/4 in. and
   reported)?
5. Writing the D/C flag overwrites beam `Comments`, as the graph did. Should a
   dedicated parameter be used so user comments are preserved?
6. Should the tool match marks case-sensitively and by the first token only
   (current behaviour), or require exact marks?
7. Should the highlight track only beams updated in this run, rather than any
   tagged beam whose Comments contains `DC<n>` (graph behaviour)?
8. Should highlight regions have padding around the tag, or follow the beam
   instead of the tag?
9. Are DC1-DC6 the complete category set, or can RISA emit more?
10. Is the first header row's control content (`0;`, `Opt2`) significant, for
    example to pick a design option?
11. Should the usage-tracking CSV from the graph be replaced by anything?

## Backlog

- Configurable parameter names and column mapping once the workflow is final.
- CSV input (`Abeam_floor study.csv` uses one header row and no D/C column).
- Optional "clear highlights" action without importing.
- Live acceptance and promotion decision.
