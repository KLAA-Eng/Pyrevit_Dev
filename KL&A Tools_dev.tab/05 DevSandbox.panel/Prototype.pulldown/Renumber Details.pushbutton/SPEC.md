# Renumber Details

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Renumber Details.pushbutton` |
| Tool ID | `devsandbox.renumber-details` |
| Path aliases | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Renumber Details.pushbutton`; `KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/Renumber Details.pushbutton` |
| Version inputs | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Renumber Details.pushbutton/bundle.yaml`; `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Renumber Details.pushbutton/script.py`; `lib/renumber_details/__init__.py`; `lib/renumber_details/layout.py`; `lib/renumber_details/numbering.py`; shared `lib/GUI/SelectFromDict.py` (sheet picker) |
| Maturity | Prototype |
| Tool version | `v0.0` |
| Status/origin | DevSandbox prototype; KL&A conversion of Dynamo `Renumber Details on Sheet_v1.01.0.dyn` (designer: Logan Madden). |
| Maintainer | KL&A Tools team |
| Revit versions live-tested | None yet; live acceptance pending. |

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.14.2026 | Planned pyRevit conversion of the Renumber Details on Sheet Dynamo graph with preview, confirmation, two-pass writes, and double-wide band ordering. | Branch `dev.renumber-details`; pending next main delivery. |

## Purpose and workflow

Detail sheets are numbered per the KL&A graphics standard: detail 1 is the
lower-right detail, numbers run up each column, and columns are read right to
left. Renumbering by hand after rearranging a sheet is slow and error-prone.
This command proposes and writes the standard numbering for one or many
sheets.

1. Click **Renumber Details**. The sheet picker lists every non-placeholder
   sheet as `Number - Name`; the active sheet is pre-checked when a sheet is
   the active view.
2. Check sheets and click **Preview Renumbering**.
3. If an untitled viewport (for example a key plan) already holds a number
   the details need, choose **Move them to free numbers** or **Skip those
   sheets**. Closing the dialog cancels with no change.
4. Review the output window: per sheet, a table of order, view, current
   number, new number and status, plus any **Check:** messages. Sheets with
   an uncertain layout are titled `(REVIEW ORDER)`.
5. Confirm with **Renumber**, **Renumber unflagged sheets only** (offered
   when some sheets are flagged), or **Cancel**.
6. Review the result summary and any reported problems.

### Ordering rule

- Viewports are measured on the sheet with `Viewport.GetBoxOutline()` and
  `Viewport.GetLabelOutline()`; the view's model extents are not used.
- Details whose X extents overlap by more than 25% of the narrower detail
  share a column. A wide detail spanning two columns links them into one
  **band**. Bands are read right to left.
- Within a band, rows are read bottom to top and right to left within each
  row. A single column is the one-column case of this rule (bottom to top).
- Rows are matched on title lines (bottom of the title outline) because KL&A
  titles align along a row even when detail outlines differ in height.
  Bottoms within 1 in, or within half the shorter detail's height, are one
  row.

## Inputs and prerequisites

- An open Revit project (not a family document) with at least one sheet.
- Details placed as viewports. Viewports whose type parameter **Show Title**
  is not `1` (Yes) are not renumbered, matching the Dynamo graph.
- Schedules, revision schedules, and other non-viewport sheet items are never
  touched (they are not viewports).
- No title block, title block parameter, or package is required.

## Outputs and effects

- Writes the **Detail Number** parameter of titled viewports on the selected
  sheets, as plain integers `1..n` in the order above.
- Optionally (step 3) writes a free number above the detail range to an
  untitled viewport that blocks a needed number.
- All writes happen in one Revit transaction named `Renumber Details on
  Sheet` (one undo step), with one sub-transaction per sheet. Each changing
  viewport first receives a unique temporary number (`RN-TMP-n`), then its
  final number, so Revit never sees duplicates. Unchanged viewports are not
  written.
- A sheet whose writes fail is rolled back alone and reported; other sheets
  commit. After commit every final number is read back and mismatches are
  reported.
- Cancelling at any prompt leaves the model unchanged.
- pyRevit output: preview tables with linkified sheets, warnings, excluded
  viewports with reasons, and a result summary.

## Dynamo parity

| Dynamo input or step | pyRevit equivalent | Parity |
| --- | --- | --- |
| Data-Shapes MultipleInputForm++ sheet list (`Number - Name`, all `OST_Sheets`) | Shared `select_from_dict` picker of non-placeholder sheets; active sheet pre-checked | Improved: placeholders removed; active sheet default. |
| `Sheet ByName` (Genius Loci) to resolve chosen numbers | Picker returns sheet elements directly | Improved: no name lookup ambiguity. |
| archi-lab `Sheets.Viewports` | `ViewSheet.GetAllViewports()` | Same. |
| Filter viewports where type `Show Title` == 1 | Same filter; excluded viewports listed with reason | Same (reported). |
| Rhythm `Viewport.LocationData` box and center | `GetBoxOutline()`, plus `GetLabelOutline()` for title rows | Improved: title rows resist oversized outlines. |
| Rhythm `Sheet.Titleblock` + `Sheet Width`/`Sheet Height` to find the sheet's lower-right corner | Not needed: rightmost band and bottom row define detail 1 | Changed: removes the title block dependency and its failure modes. |
| DTL #1 = viewport centre closest to lower-right corner | First item of rightmost band, bottom row, rightmost | Same result on standard sheets. |
| Bottom row = outline bottoms within 1 in of DTL #1 | Rows within 1 in or half the shorter height, per band | Improved: every row, not only the bottom one. |
| Column groups from bottom-row X ranges (details outside any range were dropped) | Bands from X overlap of all details | Improved: no detail is silently skipped. |
| Double-wide sort by distance from the bottom detail's top corner | Row-by-row reading within a band | Improved: deterministic; fixes whitepaper failure 1. |
| Sequence 100..119 temporary numbers ("reset for duplicate avoidance") | Unique `RN-TMP-n` temporaries checked against every number on the sheet | Improved: cannot collide with existing numbers. |
| Sequence 1..20 final numbers via String from Object | `1..n` strings, no count limit | Improved: Dynamo stopped at 20 details. |
| `Element.SetParameterByName("Detail Number")`, no preview | Preview table, confirmation, one transaction, per-sheet rollback, read-back check | Improved. |
| Untitled viewport already using a needed number (Dynamo errored on that element) | Choose move-to-free-number or skip sheet before preview | Improved. |
| Usage tracker CSV on `J:\Standards Committees\...` | Not ported | Dropped: network logging is outside command scope; see open questions. |
| Logo image, `TEST SHEET` and manual override nodes | Not ported | Dropped: test-only or cosmetic. |

## Resilience improvements

- Validates the document and selection before any change; no title block or
  network path is needed.
- Viewport positions that cannot be read block that sheet instead of
  producing a wrong order.
- Two-pass writes inside sub-transactions; failures roll back per sheet and
  are listed; Revit commit status and read-back values are checked.
- Ambiguity detection: overlapping outlines (oversized detail extents),
  half-row offsets, partly shared columns, stacked details in a row, and
  bands of three or more columns are reported per sheet and flag the sheet.
- `ElementId.Value`/`IntegerValue` compatibility for Revit 2024-2026.

## Limits and compatibility

- Designed for Revit 2024 and later; not live-tested in any version yet.
- Sheets not arranged per the KL&A standard may still get an unexpected
  order. The command flags the layouts it can detect; users must review the
  preview.
- An oversized outline is located by its title. If the title is also
  misplaced or missing, the order may be wrong (reported).
- Numbers are plain integers starting at 1; prefixes are not supported (the
  Dynamo graph had none).
- Untitled viewports keep their numbers unless the user chooses to move a
  conflicting one.

## Acceptance criteria

1. With a sheet active, the picker opens with only that sheet checked; with a
   non-sheet view active, nothing is checked.
2. Cancelling the picker, the conflict prompt, or the confirmation leaves
   every Detail Number unchanged and creates no undo entry.
3. On a standard single-column sheet the preview numbers the lower-right
   detail 1 and proceeds up each column, columns right to left.
4. On the whitepaper "double wide w/ error" sheet (S-xx3) the preview gives
   A..M as 1..13 in letter order, with no review flag.
5. On a sheet where one detail's outline overlaps its neighbors, the order is
   still the standard order and the sheet is marked `(REVIEW ORDER)` with an
   overlap message naming the detail.
6. Reversing the order of existing numbers on a sheet (n..1 to 1..n)
   succeeds in one run without a duplicate-number error.
7. Viewports whose type has Show Title other than Yes are listed as not
   renumbered and keep their numbers unless the user picks **Move them to
   free numbers** for a conflicting one.
8. After **Renumber**, one undo restores every original number.
9. A sheet with more than 20 details is fully renumbered.
10. `tests/renumber_details_layout_test.py` and
    `tests/renumber_details_numbering_test.py` pass on the bundled CPython.

## Live Revit acceptance checklist

Pending; nobody has run this command in Revit yet.

- [ ] Revit 2024: criteria 1-9 on a copy of a project detail set.
- [ ] Revit 2025: criteria 3, 6, 8.
- [ ] Revit 2026: criteria 3, 6, 8 (confirms `ElementId.Value` path).
- [ ] Confirm `Show Title` integer meanings in the KL&A template viewport
      types (see open questions).
- [ ] Confirm `GetLabelOutline()` bottoms align for KL&A title families.

## Validation evidence

| Date | Extension release | Revit version | Scenario | Result | Evidence link or location |
| --- | --- | --- | --- | --- | --- |
| 2026-12-14 | Unreleased | None (CPython 3.12) | Ordering and numbering unit tests on synthetic rectangles | Pass | `tests/renumber_details_*_test.py` |

Automated checks do not prove Revit transactions, dialogs, or live sheet
geometry.

## Open questions for the owner

1. `Show Title` filter: the graph kept only value `1`. Confirm 1 means Yes in
   the KL&A viewport types and whether any other value (for example a "Yes
   if multiple" style option) should also be renumbered.
2. Titled legend viewports are renumbered (Dynamo parity). Should legends be
   excluded?
3. Is row-by-row reading correct for bands of three or more columns linked by
   a wide detail (for example a full-width plan above details)? These sheets
   are currently flagged for review.
4. Default for a conflicting untitled viewport: move or skip? The command
   asks each run.
5. Should the Dynamo usage-tracking CSV be replaced by a central pyRevit
   telemetry approach?

## Backlog

- Live Revit acceptance (checklist above).
- Optional selection of the start number or a prefix if the standard ever
  needs one.
- Optional on-sheet highlight of flagged viewports.
