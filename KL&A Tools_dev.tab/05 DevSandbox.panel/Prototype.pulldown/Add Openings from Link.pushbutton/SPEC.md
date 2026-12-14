# Add Openings from Link

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Add Openings from Link.pushbutton` |
| Tool ID | `devsandbox.add-openings-from-link` |
| Path aliases | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Add Openings from Link.pushbutton`; `KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/Add Openings from Link.pushbutton` |
| Version inputs | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Add Openings from Link.pushbutton/bundle.yaml`; `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Add Openings from Link.pushbutton/script.py`; `lib/linked_openings/__init__.py`; `lib/linked_openings/planning.py`; `lib/linked_openings/settings.py`; `lib/GUI/SelectFromDict.py` (shared link picker); pyRevit-bundled `rpw.ui.forms.FlexForm` (settings dialog) |
| Maturity | Prototype |
| Tool version | `v0.0` |
| Status/origin | DevSandbox prototype; KL&A conversion of Dynamo `Add Openings from Linked Model_v1.01.0.dyn` |
| Maintainer | KL&A |
| Revit versions live-tested | None yet; live acceptance is pending. |

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.14.2026 | Planned first conversion of the Dynamo graph: multi-wall or whole-link scope, link-transform-correct placement, preview, duplicate/overlap/curtain-wall/spanning detection with reasons. | Branch `dev.add-openings-linked`; pending owner review and next main delivery. |

## Purpose

Structural modelers need door and window openings in structural walls that
match the architect's linked doors and windows. The Dynamo graph did this one
linked wall at a time through Dynamo Player. This command places the KL&A
adjustable opening families (defaults `Door-Opening Adjustable KLAA 17SE:Adjustable`
and `Window-Opening Adjustable KLAA 17SE:Adjustable`) in the nearest host wall,
on the nearest host level, at the linked sill elevation, sized from the linked
element plus optional increases.

## Workflow

1. Click **Add Openings from Link** in a project model.
2. If more than one loaded Revit link exists, choose the architectural link
   (the last used link is pre-checked). With one loaded link it is chosen
   automatically.
3. One settings dialog: door opening type, window opening type, place doors /
   place windows, search tolerance (ft), door and window width/height increases
   (ft), and scope (**Pick walls in the link** or **All doors and windows in the
   link**). Values are remembered per user via pyRevit script config. Invalid
   values re-open the dialog with the error listed.
4. For **Pick walls in the link**, pick one or more walls in the chosen link
   (only walls in that link are selectable) and click Finish.
5. A preview lists how many door and window openings will be placed and groups
   the skipped linked elements by reason. Choose **Yes** to place, **No** to
   cancel without changes.
6. Review the pyRevit output report: placed openings (linkified), host wall,
   level, size and sill, and every linked element not placed with its reason.

## Inputs and prerequisites

- An open project document (not the Family Editor), Revit 2024 or later.
- At least one loaded Revit link containing doors and/or windows hosted in walls.
- Host walls modeled at the architectural door/window locations, with straight
  location lines.
- Host levels.
- Door opening families must be in the Doors category and window opening
  families in the Windows category, with writable instance length parameters:
  doors `Door Width` (or `Width`), `Door Height` (or `Height`); windows `Width`
  (or `Window Width`), `Height` (or `Window Height`); both `Sill Height`.
- Linked elements must provide `Width`/`Height` (instance or type; built-in
  door/window/family width and height as fallback) and `Sill Height`.

## Outputs and effects

- Creates wall-hosted family instances of the chosen opening types in one
  transaction named `Add Openings from Link`; each opening is created in its own
  subtransaction so a failing element is rolled back alone and reported.
- Sets the instance width, height and sill height. Width grows about the centre;
  height grows upward from the sill (Dynamo behavior).
- If no opening is placed, the transaction is rolled back and the model is
  unchanged. An unexpected error rolls back the whole run.
- Writes the remembered dialog values and link name to the user's pyRevit
  config. Writes no other files. The Dynamo shared-drive usage logger is not
  reproduced.

## Dynamo parity

| Dynamo input or step | pyRevit equivalent | Parity |
| --- | --- | --- |
| `_Window Opening Family Type` (any family type) | Window type combo, Windows category only, default `Window-Opening Adjustable KLAA 17SE:Adjustable` | Changed: limited to the Windows category to prevent placing a non-window family (whitepaper requirement). |
| `_Door Opening Family Type` (any family type) | Door type combo, Doors category only, default `Door-Opening Adjustable KLAA 17SE:Adjustable` | Changed: limited to the Doors category. |
| `Links` (Rhythm link picker, matched by name) | Automatic when one link is loaded; otherwise list picker with last link remembered | Improved |
| `Search Tollerance (ft)` default 1 | Search tolerance (ft) default 1, must be > 0 and <= 10 | Same (validated) |
| Window/Door width/height increase (ft) default 0 | Same four fields, default 0, limited to +/-20 ft | Same (validated) |
| `Select Linked Element` (one wall) | `PickObjects(LinkedElement)` filtered to walls in the chosen link, or whole-link scope | Improved: many walls per run or all linked doors/windows. |
| `GetAllElementsFromLinks++` + `Get Host Element` filter | Collect link Doors/Windows whose `Host` is a picked wall | Same |
| Location point used in link coordinates | Location transformed by `RevitLinkInstance.GetTotalTransform()` | Improved: fixes the base point / internal origin Z limitation and rotated/shifted links. |
| Host search: all host walls, axis-aligned bounding box widened by tolerance in its thin direction, point +0.01 ft | Nearest straight host wall whose location line spans the point and whose body band (from location line and thickness) widened by the tolerance contains it, at the opening mid-height | Improved: works for angled walls and reports when nothing qualifies. |
| `NearestLevel` (host level nearest the linked level) | Host level nearest the transformed linked level elevation (`Level.ProjectElevation`) | Same |
| Sill = arch sill + arch level elevation - host level elevation | Same formula in host internal coordinates | Same |
| `Width`, `Height`, `Sill Height` read (instance or type) | Same names, instance first then type, built-in fallback | Same |
| Window writes `Width`/`Height`/`Sill Height`; door writes `Door Width`/`Door Height`/`Sill Height` | Same names first, with alternates for compatible custom families | Same |
| `FamilyInstance.ByHostAndPoint` | `NewFamilyInstance(point, symbol, host, level, NonStructural)` in a transaction | Same |
| Overlapping increased openings fail the run | Overlaps detected beforehand; first kept, later reported | Improved |
| Elements spanning several walls cannot find a host | Reported as "extends past a wall end" or "above/below the wall" | Improved |
| Curtain walls not supported | Linked elements hosted in curtain walls and picked curtain walls are reported | Improved |
| No duplicate protection on rerun | Skips when an opening of the chosen type already exists at the location in that host wall | Improved |
| Usage tracker CSV on `J:\` | Not reproduced | Dropped: shared-drive logging is outside the extension's scope (open question). |

## Resilience improvements

- Prerequisites are validated before any change: project document, loaded link,
  opening types loaded for each enabled kind, valid numeric settings.
- Link transform handling removes the project base point / internal origin
  requirement from the whitepaper.
- Pure, unit-tested planning: host matching, level, sill, size, duplicates and
  overlaps (`lib/linked_openings/`).
- Per-element subtransactions; failures are reported, not swallowed; nothing is
  kept when nothing is placed.
- Dry-run preview before committing.
- ElementId values read through `Value` with `IntegerValue` fallback for Revit
  2026.

## Limits

- Curved host walls are ignored (counted in the report); curved linked walls
  can be picked but their openings will usually find no straight host.
- Host walls whose location line is a core line use a conservative
  full-thickness band on both sides of the location line.
- Host vertical extent comes from the wall bounding box; walls with edited
  profiles may accept or reject openings imprecisely.
- Phases and design options of linked elements are not filtered; demolished
  linked doors/windows are processed like any other.
- Openings are not flipped to match the linked element's facing/hand.
- Duplicate detection compares centre and sill within 0.1 ft for instances of
  the chosen type only; overlap with other hosted doors/windows uses their size
  parameters or, failing that, their bounding box.
- The settings dialog is the pyRevit-bundled rpw FlexForm, not the KL&A styled
  window template.

## Acceptance criteria

1. With one loaded link the link prompt is skipped; with several, the picker
   shows each loaded link and pre-checks the last used one.
2. Closing the settings dialog, cancelling the wall pick, or answering **No** to
   the preview leaves the model unchanged.
3. A non-numeric value, a tolerance <= 0 or > 10, an increase beyond +/-20 ft,
   both kinds cleared, or an enabled kind with no loaded type re-opens the
   dialog with the error listed.
4. Settings reopen with the last accepted values in a new session.
5. Only walls in the chosen link can be picked.
6. For each linked door/window hosted in a picked wall (or any wall in
   whole-link scope), exactly one outcome is reported: placed, skipped with a
   reason, or failed with a reason.
7. A placed opening is hosted by the nearest host wall within the tolerance, on
   the host level nearest the linked level, with absolute sill elevation equal
   to the linked sill elevation, and width/height equal to the linked values
   plus the kind's increases.
8. Placement is correct when the link is shifted, rotated, or its internal
   origin/base point elevation differs from the host.
9. Rerunning on the same walls places nothing new and reports "Already exists".
10. Increased openings that would overlap are reported; the first along the
    wall is placed.
11. Elements hosted in curtain walls, extending past a host wall end, or
    extending above/below the host wall are skipped with those reasons.
12. If every placement fails, the transaction is rolled back and the report says
    the model is unchanged.

Criteria 6-7 and 9-11 are covered on plain coordinates by
`tests/linked_openings_planning_test.py`; criteria 3-4 by
`tests/linked_openings_settings_test.py`. Everything else needs live Revit.

## Live Revit acceptance checklist

Live acceptance is pending; nobody has run this in Revit yet.

- [ ] Revit 2024, 2025 and 2026: command loads, settings dialog renders, values persist.
- [ ] Origin-to-origin link: openings match linked doors/windows on one wall and on several walls.
- [ ] Link placed by shared coordinates with a different base point elevation: sills and levels correct.
- [ ] Rotated link: openings land in the correct walls.
- [ ] Double wall offset ~1.5 ft: skipped at tolerance 1, placed at tolerance 2.
- [ ] Window/door increases applied; overlapping increases reported, not failing.
- [ ] Curtain wall with door panel: reported as curtain wall.
- [ ] Rerun: all reported as already existing.
- [ ] Custom opening type lacking an instance width parameter: each reported as failed and nothing kept.
- [ ] Undo removes the whole run in one step.

## Open questions for the owner

- Should doors/windows in curtain walls receive a single opening sized to the
  curtain panel, or stay unsupported?
- Should the window height increase grow only upward (Dynamo) or split
  above/below the linked opening?
- Is restricting the opening types to the Doors/Windows categories acceptable,
  or are generic-model opening families used?
- Should demolished or design-option linked elements be excluded?
- Is the Dynamo usage logging to `J:\Standards Committees\Team Dynamo` required
  for pyRevit tools?
- Should the settings dialog move to a KL&A-styled XAML window (needs a UI
  Gallery launcher entry)?

## Backlog

- Curved host wall support (arc distance and angle along the wall).
- Optional facing/hand flip to mirror the linked element.
- Compound-structure-accurate bands for core location lines.
- Optional exclusion of demolished phases.
- KL&A-styled settings window.
