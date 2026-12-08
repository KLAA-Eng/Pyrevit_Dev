# Import Smart Hangers

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Import Smart Hangers.pushbutton` |
| Tool ID | `devsandbox.import-smart-hangers` |
| Path aliases | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Import Smart Hangers.pushbutton`; `KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/Import Smart Hangers.pushbutton` |
| Version inputs | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Import Smart Hangers.pushbutton/bundle.yaml`; `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Import Smart Hangers.pushbutton/script.py`; `lib/smart_hanger_import.py` |
| Maturity | Prototype |
| Tool version | `v0.0` |
| Status/origin | Prototype; KL&A custom port of the `Smart hanger Import_v1.0.0.dyn` Dynamo script (TSL, 01.15.2026). Unreleased prototype; first live run passed, full acceptance pending. |
| Maintainer | KL&A |
| Revit versions live-tested | Revit 2024 (pyRevit 6.5.3), user smoke run |

## Purpose and workflow

Fills the smart hanger family's types from the hanger schedule workbook so
the Hanger Key schedule shows each hanger's designation, fasteners, members,
capacities and remarks. The workbook can be filled by hand or from the
Simpson hanger design workflow.

1. Load the `Hangers_Clever_KLAA` family (for example
   `Hangers_Clever_KLAA_22SY`) with a type named `H_Dummy`, and the Hanger
   Key schedule.
2. Run the command. A file dialog asks for the hanger schedule workbook
   every run, opening in the last workbook's folder (or the model's folder).
   The sheet `RVT_out` (or the last sheet used) is read; without it, pick a
   sheet.
3. With more than one `Hangers_Clever_KLAA*` family loaded, pick one.
   Without an `H_Dummy` type, pick the type to use as the template.
4. A dialog shows the counts (new, updated, to delete, kept) with the type
   names and any sheet warnings under "Show details". Choose `Apply`,
   `Apply without deleting` (only offered when something would be deleted),
   or `Cancel`.
5. The output window reports new types with their values, updated types with
   each changed parameter (old and new value), types already up to date,
   deleted or kept types, and notes.

## Inputs and prerequisites

- A project document (family documents stop with a message).
- A loaded family whose name starts with `Hangers_Clever_KLAA`.
- An `.xlsx`, `.xlsm` or `.xls` workbook. It is read with the `xlrd` package
  that ships with pyRevit, so Excel need not be installed and the workbook
  may be open in Excel (the last saved copy is read).
- Sheet layout (as in `Hanger Schedule v240122.xlsx`): the first non-blank
  row is the header; one hanger per row below it. The `Mark` column is the
  type name. Every non-blank header names a type parameter to write; the
  current columns are `Mark`, `Designation`, `Fastener-Hdr`, `Fastener-Jst`,
  `Fastener-TF`, `Header`, `Joist`, `Bearing`, `Uplift`, `Remarks`. Columns
  are matched by header text, not position.

### Implementation inventory

- Entry point: `script.py` (family and template choice, workbook read,
  confirmation, one transaction, report).
- `lib/smart_hanger_import.py`: cell text, sheet parsing (`read_schedule`),
  create/update/delete/keep decisions (`plan_sync`), number and Yes/No text
  parsing; covered by `tests/smart_hanger_import_test.py`.

## Outputs and effects

Decisions, matching type names to Marks without regard to case:

| Type | In the sheet | Placed in the model | Result |
| --- | --- | --- | --- |
| Template (`H_Dummy`) | any | any | Never changed or deleted; a sheet row naming it is skipped with a note. |
| No type yet | yes | - | Duplicated from the template, named by Mark, then filled. |
| Existing | yes | any | Filled from its row (placed hangers update with it). |
| Existing | no | yes | Kept unchanged and listed. |
| Existing | no | no | Deleted with `Apply`; kept with `Apply without deleting`. |

- Parameter values: text parameters get the cell text; number parameters
  (for example a force `Bearing`) are set with `SetValueString` in the
  project's display units, falling back to a plain number; integer and
  Yes/No parameters take whole numbers or Yes/No/True/False/x. A blank cell
  clears a text parameter and leaves a number parameter unchanged. Numeric
  cells are written without a trailing `.0` (`1430`).
- Sheet rows without a Mark are skipped (with a note when the row has other
  values); a repeated Mark keeps the first row; a Mark with characters Revit
  refuses in names (backslash, colon, braces, brackets, pipe, semicolon,
  angle brackets, question mark, backtick, tilde) is skipped.
- Columns with no matching type parameter (for example `Mark`, when the
  family has no type parameter of that name) and read-only parameters are
  listed once in the notes and not written.
- All changes are one undoable transaction, `Import Smart Hangers`. A type
  that cannot be created or deleted (for example owned by another user in a
  workshared model) is listed in the notes; the rest still applies.
- The workbook path and sheet name are remembered in the pyRevit user config
  for the next run (the file dialog opens in that folder).
- An unexpected error is shown in a Revit dialog with the traceback under
  "Show details", rather than in pyRevit's output window.

## Changes from the Dynamo script

- No Dynamo, Dynamo packages (Clockwork, Genius Loci, archi-lab) or Excel
  installation needed; the family and the template type are found rather
  than picked from two Family Types inputs.
- Columns are matched by header, so adding or reordering columns needs no
  script change; number handling follows each parameter's type instead of
  fixed `Bearing`/`Uplift` conversion.
- Deletions are previewed and can be skipped; every change is reported.
- "Placed" means at least one instance of the type in the model (the Dynamo
  graph tested instances' owner views to the same effect).

## Limits and compatibility

- Renaming a Mark in the sheet creates a new type; the old type is kept if
  placed (re-assign its hangers and rerun to delete it).
- Two types sharing the same tag value show `<varies>` in the Hanger Key;
  the command does not merge them.
- Formula cells are read from the values Excel last saved.
- Revit 2024 and later is the repository design target; no Revit version has
  live evidence yet.

## Validation evidence

| Date | Extension release | Revit version | Scenario | Result | Evidence link or location |
| --- | --- | --- | --- | --- | --- |
| 12.08.2026 | `0.0.15-dev` | None (CPython 3.12, pyRevit's xlrd 1.1.0) | `tests/smart_hanger_import_test.py`: sheet parsing, plan decisions, value parsing, and a read of the `RVT_out` sheet of a generated `.xlsx` through xlrd | Pass | Local run on `dev.smart-hanger-import` |

| 12.08.2026 | `0.0.15-dev` | Revit 2024, pyRevit 6.5.3 (IronPython 2.7.12) | User run: workbook picked, preview shown, Apply imported the hanger types | Pass (reported by the user) | Live run on `dev.smart-hanger-import` |

The live run is a user-reported smoke test; the remaining items below are not
yet individually confirmed.

### Validation boundary

Live Revit 2024+ acceptance must confirm, on `Smart Hanger Test R_24.rvt`
with `Hanger Schedule v240122.xlsx`: new types duplicated from `H_Dummy`,
values in the Hanger Key (including `Bearing` and `Uplift` units), placed
types kept, unplaced types deleted or kept per the choice, undo of the one
transaction, and a workbook open in Excel being read.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| v0.0 | Unreleased | 12.08.2026 | First DevSandbox port of the Smart hanger Import Dynamo script. | Pending commit on `dev.smart-hanger-import`; pending next main delivery. |

Versions reconstruct meaningful main-release deliveries. Intermediate dev work
is grouped into its delivered snapshot; meaningful changes absent from current
main are planned and explicitly Unreleased. Dates use MM.DD.YYYY.

## Backlog

- Live Revit acceptance (see Validation boundary).
- Optional: flag types whose Hanger Key tag would show `<varies>`.
- First live runs (12.08.2026, pyRevit 6.5.3, Revit 2024): a blank output
  window hid an `AttributeError` from `DB.Element.Name.GetValue`, which that
  IronPython does not support; names are now read with `element.Name`
  (falling back to `DB.Element.Name.__get__`); the next run passed.
