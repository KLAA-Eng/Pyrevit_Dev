# Import Excel to Schedule

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Import Excel to Schedule.pushbutton` |
| Tool ID | `devsandbox.import-excel-to-schedule` |
| Path aliases | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Import Excel to Schedule.pushbutton`; `KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/Import Excel to Schedule.pushbutton` |
| Version inputs | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Import Excel to Schedule.pushbutton/bundle.yaml`; `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Import Excel to Schedule.pushbutton/script.py`; `lib/excel_schedule_import/__init__.py`; `lib/excel_schedule_import/grid.py`; `lib/excel_schedule_import/mapping.py`; `lib/excel_schedule_import/values.py`; `lib/excel_schedule_import/plan.py`; `lib/excel_com.py`; `lib/GUI/SelectFromDict.py` |
| Maturity | Prototype |
| Tool version | `v0.0` |
| Status/origin | DevSandbox prototype; KL&A conversion of Dynamo `Import Excel to Revit_v1.01.0.dyn` |
| Maintainer | KL&A |
| Revit versions live-tested | None yet; live acceptance pending. |

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.14.2026 | Planned pyRevit conversion of the Import Excel to Revit Dynamo graph with key-schedule picker, validated header mapping, update-by-Key-Name, optional confirmed removal and typed value conversion. | Branch `dev.excel-schedule-import`; pending owner review. |

Follow `docs.ai/TOOL_VERSIONING.md`. Dates use MM.DD.YYYY.

## Purpose

Structural teams keep tabular data (for example CFS or precast wall
schedules) in Excel and need it shown in a Revit schedule on a sheet. The
Dynamo graph `Import Excel to Revit_v1.01.0.dyn` (with the whitepaper
*Linking Excel to Revit Schedule*) wrote every worksheet row as a new row of a
key schedule. This command performs the same one-way Excel-to-Revit import
directly in pyRevit, validates the workbook against the schedule before any
change, and updates existing rows instead of appending duplicates.

The data is not linked to model elements and nothing is written back to
Excel (one-way by design, confirmed in the whitepaper review comments).

## Workflow

1. Click **Import Excel to Schedule**.
2. Pick the key schedule. Only key schedules are listed (view templates,
   revision and keynote schedules are excluded). The active key schedule, or
   the last one used, is preselected.
3. Pick the workbook (`.xlsx`, `.xlsm`, `.xls`). The dialog opens in the last
   folder used.
4. If the workbook has several worksheets, pick one. The last sheet used, or
   the template's `Excel to Revit` sheet, or the first sheet is preselected.
5. The output window shows the column mapping table: each worksheet column,
   its header, whether it matched a schedule field, the field's storage type,
   and why unmatched columns are skipped. Writable schedule fields that have no
   worksheet column are listed as left unchanged.
   - If no column matches a writable field, the command stops.
   - If some columns do not match, a dialog lists them and asks whether to
     continue with the matched columns.
6. Choose how worksheet rows match existing keys:
   - a `Key Name` column (recommended when present);
   - **Row number** (worksheet row 2 is key `1`, row 3 is key `2`, ...),
     which reproduces the template's numbered keys and is recommended when
     there is no `Key Name` column;
   - any matched text or integer column.
   The **Remove keys not in the worksheet** switch is off by default.
7. Review the confirmation: number of keys created and updated, values
   written, and the count of row/cell problems (listed in the output window).
8. If removal was switched on and some existing keys are not in the
   worksheet, a second dialog lists them (first 40 by name, then a count) and
   offers **Delete listed keys**, **Keep them** or **Cancel import**.
9. The import runs in one transaction. The output window reports counts,
   skipped rows, conversion errors and any value Revit rejected.

## Inputs and prerequisites

- An open project model (not a family) with at least one key schedule, for
  example the KL&A "Excel to Revit" key schedule inserted from the container
  file.
- Microsoft Excel installed (read through `lib/excel_com.py`).
- Worksheet layout: the first used row holds headers; each later row is one
  key. A header matches a schedule field by parameter name, otherwise by a
  unique column heading, ignoring case and repeated spaces. A `Key Name`
  header maps to the built-in key name.
- Supported field types: Text (also multiline text and URL), Integer, Number,
  measurable numbers with units (length, force, and so on) and Yes/No.

## Value conversion

| Field type | Accepted cell values | Blank cell |
| --- | --- | --- |
| Text | Any value; numbers shown as in Excel General format (`1`, not `1.0`) | Clears the value |
| Integer | Whole numbers or whole-number text within the 32-bit range | Left unchanged |
| Number | Numbers or numeric text (commas are rejected, not guessed) | Left unchanged |
| Number with units | Bare numbers are read in the project's display units; text with units (for example `1'-6"` or `450 mm`) is parsed by Revit | Left unchanged |
| Yes/No | TRUE/FALSE, 1/0, Yes/No, Y/N, T/F, X | Left unchanged |

Excel error cells (`#N/A`, `#DIV/0!`, ...) and invalid values are reported
per cell (address, key, field, value, reason) and not written; other cells in
the row are still written.

## Outputs and effects

- Creates key rows for new keys and sets their Key Name.
- Updates parameters of existing keys matched by Key Name.
- Deletes keys only when the removal switch is on and the user picks
  **Delete listed keys** in the confirmation that names them.
- Does not change the schedule's fields, formatting, headers, filters or
  sorting, and never writes to the workbook (opened read-only with macros
  disabled; Excel is closed in all cases).
- Remembers the last folder, worksheet name and schedule in the pyRevit
  script configuration.
- Cancelling any dialog before the final confirmation changes nothing.

## Dynamo parity

| Dynamo input or step | pyRevit equivalent | Parity |
| --- | --- | --- |
| `File Path` input (default `.\Excel to Revit.xlsm`) | File picker that opens in the last folder used | Improved: no stale template default; the whitepaper warned that skipping the browse step imported the template. |
| `Data.ImportExcel`, sheet `Excel to Revit`, `readAsStrings` false, `showExcel` true | `lib/excel_com.py`, read-only, hidden, macros disabled, closed in `finally`; sheet chooser defaulting to `Excel to Revit` | Improved: other sheet names supported; Excel never left open. Changed: Excel is not shown. |
| `List.GetItemAtIndex` 0 (headers) / `List.RestOfItems` (data) | First used row is headers; remaining rows are data | Same; fully blank rows are skipped and counted (Improved). |
| Rhythm `Select Schedule View` (all schedules, templates excluded) | Picker limited to key schedules, templates excluded, active/last preselected | Improved. |
| archi-lab `Key Schedule` (`_viewSchedule`, `_data`, `_parameterNames`) | Direct Revit API: insert body rows, set Key Name and parameters in one transaction | Changed: rows update existing keys by Key Name instead of always appending; parameter names are validated up front with a mapping table. |
| archi-lab `_upperCase` = false | Values written as read | Dropped: the graph kept it off; no uppercase option. |
| Whitepaper: delete all rows before re-importing | Update by Key Name; optional removal of keys not in Excel with an explicit, listed confirmation (default off) | Improved. |
| Whitepaper: extra blank row after every run | Exactly the needed rows are created; the count is verified | Improved (fixed). |
| "Usage Tracker" Python node appending to `J:\Standards Committees\Team Dynamo\_Script Tracking\User Tracking\Dynamo User Log.csv` | Not implemented | Dropped: telemetry to a network share is not part of the import; see Open questions. |

## Resilience improvements

- All validation (schedule type, headers, field types, read-only fields,
  duplicate or blank keys, duplicate existing key names, cell values) runs
  before the transaction.
- One transaction; any unexpected error, or a commit that does not succeed,
  rolls back the whole import and is reported.
- New rows are identified by diffing schedule elements before and after the
  insert, not by row position; the created count must equal the planned count.
- New keys are parked on unique temporary names before final names are set,
  so final names cannot collide with Revit's auto-generated names.
- Existing keys that share a Key Name are never updated or removed; the
  matching worksheet row is reported.
- Worksheets larger than 250,000 used cells are refused with a message instead
  of freezing Revit.
- `ElementId.Value` is used where available (Revit 2026), else
  `IntegerValue`.

## Limits

- Key schedules only; ordinary (element) schedules are out of scope.
- Material, family type, image and other element-id fields are reported as
  unsupported and not written.
- Calculated, count and read-only fields are not written.
- Blank cells cannot clear Integer, Number or Yes/No values (the Revit API
  has no empty number); they are left unchanged and counted.
- Key Name matching is exact (case-sensitive, surrounding spaces ignored).
- Headers must be in the first used row of the worksheet.
- Revit 2024 and later is the design target; no version has been live-tested.

## Acceptance criteria

1. Given a model with key and non-key schedules and a schedule view template,
   the schedule picker lists only non-template key schedules.
2. Given a workbook with one sheet, no sheet dialog appears; with several
   sheets, the dialog preselects the last sheet used, else `Excel to Revit`,
   else the first sheet.
3. Given the template workbook (headers `C1`..`C20`) and the "Excel to Revit"
   schedule, the mapping table shows 20 matched Text columns and the import
   creates one key per non-blank data row with values in `C1`..`C20`.
4. Running step 3 a second time with **Row number** creates no new keys,
   updates the same keys, and leaves no extra blank row.
5. A header that matches no field, a duplicated header, a blank header over
   data, or a calculated/read-only field appears in the mapping table with a
   reason, and the user is asked before continuing; if no column is writable
   the command stops with no change.
6. Text `abc` in an Integer field, `2` in a Yes/No field and `#N/A` in any
   field are each listed with cell address, key, field, value and reason, and
   the rest of their row is written.
7. A bare number in a length field is stored in the project's display length
   unit; `1'-6"` is stored as 1.5 ft.
8. With removal off, keys absent from the worksheet are kept and listed in the
   output. With removal on, they are deleted only after **Delete listed keys**
   in a dialog that names them; **Keep them** imports without deleting and
   **Cancel import** changes nothing.
9. Blank or duplicate keys in the selected key column skip the row and are
   reported; existing keys that share a name are not updated or deleted.
10. Excel is not left running after success, cancellation at the sheet dialog,
    or a read error, and the workbook file is unchanged.
11. If any model change fails unexpectedly, no change remains in the model and
    the error is shown.

Automated tests (`tests/excel_schedule_import_test.py`) cover header mapping,
row diffing (create/update/remove candidates, skipped rows) and value
conversion. They do not prove Revit transactions, row insertion, units
parsing, dialogs or Excel COM.

## Live Revit acceptance checklist

Pending; nobody has run this command in Revit yet.

- [ ] Revit 2024: template schedule + template workbook, first import (AC 3).
- [ ] Re-import with Row number; no duplicates, no extra blank row (AC 4).
- [ ] `FilteredElementCollector(doc, schedule.Id)` returns the key elements
      and the body `InsertRow` index chosen creates exactly one key per call.
- [ ] Workbook with a `Key Name` column, update + removal flow (AC 8).
- [ ] Integer, Number, Length and Yes/No project parameters on a key
      schedule (AC 6, 7).
- [ ] Multi-sheet workbook and `.xlsx` without macros (AC 2).
- [ ] Excel process gone after success, cancel and error (AC 10).
- [ ] Revit 2025 and 2026 (ElementId `Value`, Excel PIA as raw COM object).
- [ ] Workshared model with a schedule key borrowed by another user (commit
      failure reported and rolled back).

## Open questions for the owner

1. Should the usage-tracking CSV log on `J:\` be kept? It was dropped as
   telemetry unrelated to the import; pyRevit has its own usage logging.
2. Default key matching when there is no `Key Name` column is **Row number**.
   Should the template workbook gain a `Key Name` column instead?
3. Should blank cells clear Integer/Number/Yes/No values (where the Revit
   version supports clearing) rather than leave them unchanged?
4. Should the uppercase option (`_upperCase`) return as a switch?
5. Is an Excel export (Revit to Excel) wanted as a separate command, as the
   review comments suggested?

## Backlog

- Live acceptance per the checklist above.
- Optional support for ordinary (non-key) schedules by element Mark.
- Optional material and family-type fields matched by name.
- Save the import report to CSV next to the workbook.
