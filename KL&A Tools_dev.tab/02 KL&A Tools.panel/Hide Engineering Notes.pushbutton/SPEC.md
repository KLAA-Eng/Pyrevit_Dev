# Hide Engineering Notes

## Identity

| Field | Value |
| --- | --- |
| Tool ID | `hide-engineering-notes` |
| Path aliases | `KL&A Tools_dev.tab/02 KL&A Tools.panel/Hide Engineering Notes.pushbutton`, `KL&A Tools.tab/02 KL&A Tools.panel/Hide Engineering Notes.pushbutton`, `KL&A Tools.tab/KL&A Tools.panel/Hide Engineering Notes.pushbutton` |
| Version inputs | `KL&A Tools_dev.tab/02 KL&A Tools.panel/Hide Engineering Notes.pushbutton/bundle.yaml`, `KL&A Tools_dev.tab/02 KL&A Tools.panel/Hide Engineering Notes.pushbutton/script.py`, `lib/engineering_notes.py` |
| Bundle path | `KL&A Tools_dev.tab/02 KL&A Tools.panel/Hide Engineering Notes.pushbutton` |
| Maturity | Beta |
| Tool version | `v1.2` |
| Status/origin | Released KL&A beta command; KL&A conversion of Dynamo `Hide-Unhide Engineer Notes_v1.01.0.dyn`. Last delivered version: `v1.1`; `v1.2` is planned and unreleased. |
| Last extension release affecting this command | `0.0.10-beta` |
| Maintainer | KL&A |
| Revit versions live-tested | No exact version recorded for this command. |

## Purpose and workflow

This command helps documentation teams hide or unhide KL&A engineering-note
text, and the companion `URL_KLAA_17GA` engineer-note symbol, without deleting
them. Click the ribbon button, choose **Hide engineer
notes** or **Unhide engineer notes** in the native Revit dialog, then review the
completion report in the pyRevit output window. Hold Shift while clicking for a
detailed diagnostic report.
Cancelling the dialog exits before a Revit transaction starts.

## Inputs and prerequisites

- An active Revit project document with TextNote instances, Generic
  Annotation instances, or both.
- Text note types whose normalized names begin with `KLAA - ENGINEER'S NOTE`.
  Normalization ignores leading/trailing whitespace, nonbreaking spaces,
  letter case, and straight versus curly apostrophes.
- Engineer-note symbols: Generic Annotation (`OST_GenericAnnotation`)
  instances whose **type name or family name** equals `URL_KLAA_17GA` after
  the same normalization. The name must match exactly; `URL_KLAA_17GA2` or a
  `- Copy` suffix does not match. The symbol family is optional: when it is
  not loaded, the command behaves and reports exactly as it does for text
  notes alone.
- A qualifying direct sheet or a supported view placed on a sheet whose
  **Appears In Sheet List** parameter is enabled.
- Supported view types: Engineering Plan, Floor Plan, Ceiling Plan, Section,
  Elevation, Legend, Drafting View, Detail, Schedule, and Drawing Sheet.

## Outputs and effects

The command changes individual TextNote and matching symbol visibility with
`HideElements` or `UnhideElements` inside one Revit transaction. Symbols use
the same owner-view, supported view-type, Sheet List, and placed
primary/dependent view rules as text notes. It changes graphics only; it does
not edit or delete note text, note or symbol types, sheets, or views.

The command is best-effort: it changes every valid target it can process and
reports four result classes in its pyRevit output report: changed, already in the requested
state, skipped because not hideable, and failed because a state or write check
raised an error. A failure can therefore leave other valid targets changed.
Shift-click diagnostics identify exclusions and the first reported failures.

When at least one matching symbol exists in the model, the report shows the
five result counts separately under **Engineer notes (text)** and
**Engineer symbols (URL_KLAA_17GA)**. Otherwise it shows the notes-only count
lines. Failed counts are element counts: an element whose state check fails
counts once, and a failed `HideElements`/`UnhideElements` call counts every
element in that view's batch. The issue list still shows one message per
failure.

## Dynamo parity

| Dynamo step | pyRevit behavior | Status |
| --- | --- | --- |
| Select all text styles `KLAA - ENGINEER'S NOTE` | Text note types matched by normalized prefix. | Same |
| Select all families `URL_KLAA_17GA` (Generic Annotations category) | Generic Annotation instances matched when type or family name equals `URL_KLAA_17GA` (normalized), because the graph's name input does not say which it is. | Same; ambiguity resolved by accepting either |
| Select all views | Supported, non-template views placed on Sheet List sheets, plus direct sheets. Applied to notes and symbols alike. | Changed earlier (`v1.0`/`v1.1`) |
| Hide or Unhide (archi-lab `Views.HideElements`/`UnHideElements`) | Native `View.HideElements`/`UnhideElements` in one transaction. | Same |
| Usage tracker | Not reproduced. | Dropped |

## Limits and compatibility

- Text notes and symbols in unsupported view types, templates, views not placed on eligible
  sheets, and sheets excluded from the Sheet List are not changed.
- A primary view qualifies when it is placed on an eligible sheet or when a
  dependent view is placed there. Placed dependents are explicitly evaluated.
- The command uses permanent element visibility; users can reverse successful
  changes by choosing the opposite action or by using Revit Undo.
- Revit 2024 and later is the repository design target. This command has no
  recorded exact-version live acceptance claim.

## Validation evidence

| Date | Extension release | Revit version | Scenario | Result | Evidence link or location |
| --- | --- | --- | --- | --- | --- |
| 2026-10-05 | 0.0.10-beta | Not run | Static source and bundle review | Pass; no live Revit claim | Current release preparation |

Live Revit acceptance remains required for hide/unhide, Cancel, no matching
notes, models with and without the `URL_KLAA_17GA` symbol family, symbols
matched by family name and by type name, already-hidden notes, unhideable
notes, state/write failures, each supported view type, direct sheets, placed primary/dependent views, undo, and
ribbon presentation.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v1.0` | `0.0.0.beta` | 07.16.2026 | Delivered hide/unhide engineering-note text with eligible-sheet/view filtering, type-name normalization, action dialog, and diagnostics. | `484924b` |
| `v1.1` | `0.0.10` | 10.05.2026 | Delivered broader supported views and dependent-view handling; plain pushbutton with changed/already/skipped/failed output reporting. | `0dcb4d3` |
| `v1.2` | `Unreleased` | 12.14.2026 | Planned: also hide/unhide `URL_KLAA_17GA` engineer-note symbols (Dynamo parity) with per-kind counts; name matching moved to `lib/engineering_notes.py` with tests. | Pending next main delivery. |

Versions follow meaningful changes between adjacent mainline release snapshots,
including the listed version inputs. Earlier development iterations are grouped
into the first delivery; tab/panel moves, formatting, and metadata/documentation
changes do not create additional milestones. Dates use `MM.DD.YYYY`; released
rows use the main delivery date, and Unreleased rows use the latest meaningful
development change date.

## Extension release history

| Extension release | Date | Change summary |
| --- | --- | --- |
| `0.0.10-beta` | 2026-10-05 | Delivered broader views, dependent-view handling, and changed/already/skipped/failed completion reporting. |
| `0.0.9-beta` | 2026-10-01 | Packaged the prior delivered command unchanged. |

## Backlog

- Extract the remaining deterministic selection and result-classification
  logic into `lib/` with host-independent tests (name matching and per-kind
  counts already live in `lib/engineering_notes.py`).
- Owner decision pending: whether the Sheet List placement scope should
  remain the rule for both notes and symbols. The Dynamo graph applied to all
  views; this version keeps the existing scope unchanged.
- Refactor the command entry point into `main()` only as part of that focused
  structural change.
- Record live Revit acceptance for the broadened view-type support.
