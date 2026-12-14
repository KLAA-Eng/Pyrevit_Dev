# Beam Rxn Checker

## Identity

| Field | Value |
| --- | --- |
| Bundle path | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Beam Rxn Checker.pushbutton` |
| Tool ID | `devsandbox.beam-rxn-checker` |
| Path aliases | `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Beam Rxn Checker.pushbutton`; `KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/Beam Rxn Checker.pushbutton` |
| Version inputs | `bundle.yaml`; `script.py`; `BeamRxnDialog.xaml`; `lib/beam_rxn_checker/__init__.py`; `lib/beam_rxn_checker/capacity.py`; `lib/beam_rxn_checker/checker.py`; `lib/beam_rxn_checker/geometry.py`; shared `lib/GUI/WPF_Base.py` (`my_WPF`) and `lib/GUI/Resources/WPF_styles.xaml` |
| Maturity | Prototype |
| Tool version | `v0.0` |
| Status/origin | DevSandbox prototype; KL&A conversion of Dynamo `Beam Rxn Checker_Revit 24_v1.02.0.dyn`, `Beam Rxn Checker_Revit 25_v1.02.0.dyn` and `Beam Rxn Checker_Revit 26_v1.02.0.dyn` (script designers Nolan Maue and Logan Madden). |
| Maintainer | KL&A |
| Revit versions live-tested | None yet; live acceptance is pending. |

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | Unreleased | 12.14.2026 | Planned first DevSandbox conversion of the three Beam Rxn Checker Dynamo graphs into one pyRevit command. | Branch `dev.beam-rxn-checker`; pending next main delivery. |

Versions reconstruct meaningful main-release deliveries; dates use MM.DD.YYYY.

## Purpose and workflow

Engineers check gravity beam end reactions against the KL&A typical (TYP)
simple shear connection schedules. The command reads Start and End reaction
tags in chosen plan views, finds the girder or column that supports each tagged
beam end, assigns the cope, looks up the TYP capacity and colors the tag:

- **Blue**: the reaction is below the TYP capacity.
- **Orange**: no single supporting member was found at that end (geometry or
  modeling issue; hand check or fix the model).
- **Red**: custom connection, because the reaction is not below the capacity
  or the supporting girder is shallower than the beam.

Workflow:

1. Click **Beam Rxn Checker**. The dialog lists every non-template plan view.
   The **View type** filter defaults to `_Dynamo` when that view family type
   exists, and its views are pre-checked. Otherwise all types are listed and
   the active plan view (or plan views on the active sheet) is pre-checked.
2. Adjust the checked views (text filter, Select All/None for the visible
   rows, **Active View**), choose **LRFD** or **ASD**, and pick the TYP
   connection (TYP Shear Tab, Single Angle or Double Angle).
3. **Run Check** colors the tags and opens a report. **Reset Tag Colors**
   instead clears the overrides on every reaction tag in the checked views.
4. Review the report: each orange, red or unchecked tag is listed with links to
   the tag and beam, the reason, and which TYP connection types would pass.

The last view type, method and connection are remembered per user.

## Inputs and prerequisites

- An open project model (not a family document), Revit 2024 or later.
- Tag families `Structural_Framing_Tag_Start_Reactions_KLAA14Tag` and/or
  `Structural_Framing_Tag_End_Reactions_KLAA14Tag` loaded; the command stops
  before showing the dialog when neither is loaded.
- Beam instance parameters `Start Reaction - Total` and `End Reaction - Total`.
  Force parameters are converted to kips; other measurable types use the
  project display unit; number and text values are read as kips.
- Checked beams: Structural Framing with Structural Usage **Girder** (Revit
  enumeration value 3), family `W Shapes`, a type name starting with W8-W44
  (case-insensitive) and Length over 1 ft.
- Support columns: family `W Shapes-Column`, `HSS Rectangular-Column` or
  `HSS Square-Column`, Length over 1 ft.
- Accurate beam end extents, column base/top extents and z offsets
  (see the Dynamo whitepaper troubleshooting section).

## Outputs and effects

- One Revit transaction (`Beam Rxn Checker` or `Beam Rxn Checker - Reset
  Colors`). Any fatal error rolls it back; per-tag override failures are listed.
- Run Check replaces the element graphic override of each classified tag in the
  tag's owner view with a projection-line color: blue RGB (0, 128, 254), orange
  (255, 127, 1), red (206, 1, 1). Any other override on that tag is discarded,
  as in Dynamo. Tags that are not checked keep their current graphics.
- Reset Tag Colors clears the whole element override of every Start/End reaction
  tag in the checked views.
- The pyRevit output window shows counts by result and a table of every
  non-blue tag. No files are written; no parameters, families or tags are added.

## Dynamo parity

| Dynamo input or step | pyRevit equivalent | Parity |
| --- | --- | --- |
| R24: View Family selector, then Data-Shapes list of its views | Plan-view picker with view-type filter (default `_Dynamo`) and text filter | Improved: one dialog, any plan view, filterable. |
| R25/26: View Family input, all its views checked | Same views are pre-checked when the type is chosen | Same (default), Improved (can uncheck). |
| R25/26 case-sensitive typed `LRFD`/`ASD` | LRFD/ASD radio buttons | Improved. |
| R25/26 typed `TYP SHEAR TAB`/`SINGLE ANGLE`/`DOUBLE ANGLE`; R24 dropdown | Connection dropdown | Improved. |
| Reset Tag Colors boolean | Separate **Reset Tag Colors** button | Improved: explicit action. |
| Start/End tags by exact family name in the chosen views | Same families, tags collected per view and de-duplicated | Same. |
| Only the first tag of a beam end is colored when several views show the same beam | Every tag is colored | Improved. |
| Reset only reset tags on qualifying beams | Reset clears every Start/End reaction tag in the checked views | Changed: also clears stale colors on tags whose beam no longer qualifies. |
| Beam filter: Structural Usage = 3, family `W Shapes`, W8-W44 prefix, Length > 1 | Same rule in `checker.beam_rejection_reason` | Same; tags on excluded beams are now reported with the reason. |
| R26 `System Length` vs R24/25 `Length` | `INSTANCE_LENGTH_PARAM`, then `Length`, then `System Length` | Improved: one command for 2024-2026. |
| Column filter: W/HSS column families, Length > 1 | Same | Same. |
| Beam lines moved up by `z Offset Value` x cos(slope) | Same (`geometry.z_offset_shift`) | Same. |
| Candidate beam lines trimmed to 0.1 %-99.9 % | Same | Same. |
| Column line from location point translated by base level `ProjectElevation` + base offset, length `Length` | Vertical axis from base level `Elevation` (internal coordinates) + base offset to + Length; slanted columns use their location line | Changed: uses internal-coordinate elevation and does not add it to the location point's own Z; see open questions. |
| Point-on-line test with 1e-6 unnormalized cross/dot tolerance | Same formula and tolerance | Same. |
| Brute-force comparison with every candidate | Plan-grid index with identical matches; only tagged beams evaluated | Improved performance. |
| Exactly one candidate at the end, else orange | Same | Same; report says none or how many. |
| Column -> no cope; larger W girder -> single; equal -> double; smaller -> flag (red) | Same (`checker.cope_for_support`) | Same. |
| Capacity table [method][connection][cope][size], pass when capacity > reaction | `capacity.CAPACITY_KIPS`, strict `>` | Same values (cross-checked against all three graphs). |
| Shear-tab "Double Cope - Long" row (never selected) | Kept in the data, still unselected | Same; open question. |
| Reaction read in Dynamo display units | Force converted to kips | Improved: unit-safe. |
| Override with projection-line color in owner view | Same | Same. |
| Data-Shapes form, KL&A logo file, shared-drive usage log (`J:\...Dynamo User Log.csv`) | Not reproduced | Dropped: package and network-path dependencies; pyRevit has its own usage telemetry. |
| R24 graph also carries unused R25-style typed inputs | n/a | Dropped (dead nodes). |

## Resilience improvements

- Validates the tag families before the dialog and requires at least one view.
- Single transaction with rollback on fatal errors; per-tag failures reported.
- Element ids use `ElementId.Value` with an `IntegerValue` fallback (Revit 2026).
- Length, usage and z offset read by built-in parameter first, names second.
- Tags referencing several elements, non-framing elements, excluded beams,
  vertical framing and empty or non-numeric reactions are reported, not
  silently skipped.
- No package nodes, network paths or hard-coded project names.

## Limits and compatibility

- Inherits the Dynamo limits: simple shear connections inside KL&A schedules
  only; moment, slip-critical, axial, splice and skewed connections are still
  evaluated and must be reviewed by hand.
- Coincidence tolerance is essentially exact; beam ends must lie on the support
  location line (joined ends, accurate column extents).
- W40 and W44 beams have zero scheduled capacity in every graph, so they are
  always red ("No ... capacity is scheduled").
- Only beams with Structural Usage = Girder are checked or treated as supports.
- Linked-model elements are not considered.
- Overrides are set in the tag's owner view; dependent views follow Revit's
  behavior for their primary view.
- Revit 2024+ is the design target; no version has live evidence yet.

## Acceptance criteria

1. Given neither reaction tag family is loaded, when the command starts, then it
   stops with a message naming both families and the model is unchanged.
2. Given a `_Dynamo` view family type, when the dialog opens, then the filter
   shows `_Dynamo` and exactly its plan views are checked.
3. Given no checked views, when Run Check or Reset Tag Colors is clicked, then
   the dialog stays open with a prompt and nothing changes.
4. Given an LRFD W16 beam framing into a W18 girder with a 60 k start reaction
   and TYP Shear Tab selected, then its start tag turns blue (capacity 61 k);
   with 61 k it turns red.
5. Given a beam end on a W/HSS column line, then the no-cope row is used.
6. Given a beam end on two candidate lines or none, then the tag turns orange
   and the report states the count.
7. Given a W16 framing into a W12, then the tag is red and the report says the
   girder is smaller, with no passing connection types.
8. Given two views showing the same beam's tags, then every such tag is colored.
9. Given Reset Tag Colors, then all Start/End reaction tags in the checked views
   have no element override and the report gives the count.
10. Given a tag on a beam with Structural Usage other than Girder, then the tag
    keeps its graphics and the report lists "Structural Usage is not Girder".
11. A fatal error during the color transaction leaves no partial overrides.
12. Automated: `tests/beam_rxn_checker_*_test.py` pass; with `KLA_BEAM_RXN_DYN`
    pointing at the three source graphs the schedule cross-check passes.

## Live Revit acceptance checklist

Pending; nobody has run this command in Revit yet.

- [ ] Revit 2024: run on a project with `_Dynamo` plans; compare colors with the
      R24 Dynamo graph on the same views (LRFD and ASD, all three connections).
- [ ] Revit 2025: same comparison against the R25 graph.
- [ ] Revit 2026: same comparison against the R26 graph; confirm the
      `System Length` / `INSTANCE_LENGTH_PARAM` read and `ElementId.Value`.
- [ ] Columns based above level 0 and with base offsets: confirm beam-to-column
      ends are found (column elevation change).
- [ ] Beams with z offsets and sloped beams.
- [ ] Reaction parameters as Force (kips) and as Number; confirm kips values.
- [ ] Reset Tag Colors, undo of both actions, dependent views, active sheet.
- [ ] Dialog rendering, filter, Active View button and remembered choices.

## Open questions for the owner

1. Structural Usage = Girder (3) restricts both the checked beams and the
   supports. Filler beams set to Joist are skipped. Keep this rule?
2. Column extents: Dynamo added base level `ProjectElevation` + base offset to
   the column location point. This command uses internal `Level.Elevation` +
   base offset as the column bottom without adding the location point's Z.
   Please confirm against a Dynamo run on columns based above level 0.
3. The shear-tab "Double Cope - Long" row exists in every graph but is never
   selected. Should long double copes be detected (and how), or the row removed?
4. W40/W44 have zero capacity (always red). Intended until schedules exist?
5. Is "capacity strictly greater than reaction" (equal fails) intended?
6. Should Run Check reset previously colored tags that are no longer checked?

## Backlog

- Pick views from selected sheets (only active view/active sheet today).
- v2 suggestions (Team 2): connection-type text in a tag parameter, a freeze
  parameter to ignore reactions, and core/deck-attached column cases. The
  "run all three connection types" idea is covered by the report's
  "TYP types that pass" column without new parameters or tag families.
- Optional: export the report table to CSV.
