# Carbon GWP Pull

## Identity

- **Tool ID:** `carbon-gwp-pull`
- **Path aliases:** `KL&A Tools_dev.tab/02 KL&A Tools.panel/Carbon GWP Pull.pushbutton`; `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Carbon GWP Pull.pushbutton`; `KL&A Tools.tab/02 KL&A Tools.panel/Carbon GWP Pull.pushbutton`; formerly `KL&A Tools.tab/05 DevSandbox.panel/Prototype.pulldown/Carbon GWP Pull.pushbutton`.
- **Version inputs:** `KL&A Tools_dev.tab/02 KL&A Tools.panel/Carbon GWP Pull.pushbutton/bundle.yaml`, `KL&A Tools_dev.tab/02 KL&A Tools.panel/Carbon GWP Pull.pushbutton/script.py`, `lib/carbon_gwp/workflow.py`, `lib/carbon_gwp/chart.py`, `lib/carbon_gwp/revit_chart.py`, `lib/excel_com.py`.
- **Ribbon location:** `KL&A Tools_dev.tab/02 KL&A Tools.panel/Carbon GWP Pull.pushbutton`
- **Ribbon label:** Carbon GWP Pull
- **Maturity:** Beta
- **Status/origin:** Released KL&A Tools-panel beta command; KL&A custom replacement for an internal Dynamo workflow. Delivered v1.1 in 0.0.13-beta; planned v1.2 is unreleased on `master-dev`. Carbon live acceptance remains pending.
- **Maintainer:** KL&A
- **Tool version:** `v1.2`
- **Last extension release affecting this command:** `0.0.13-beta`
- **Compatibility:** Revit 2024 and later is the repository target. No
  command-specific live Revit version acceptance is recorded yet.

## Purpose

Beta pyRevit replacement for the Dynamo `x_Team Carbon GWP Pull_RVT 24.dyn` workflow.

The command exports selected Revit schedule table data to an Excel container
workbook, refreshes and saves the selected post-processing workbook, reads its
calculated GWP and material-volume values, and creates or updates two rendered
doughnut charts on the `SYNC TO CENTRAL` sheet. When the workbook provides no
material-volume data (Export column C), it draws only the GWP chart.

The same behavior covers the later Dynamo revision
`x_Team Carbon GWP Pull_v1.01.0.dyn` and its documented post-processing
workbook `Revit Material and GWP Quantification Post-Processing_v2.xlsx`.

## Inputs

- Exactly three exportable Revit schedules selected from the active model. The
  selector excludes schedule templates and titleblock revision schedules, and
  pre-checks these defaults when present:
  - Material schedule, first available in this order:
    1. `Material Classfication, Area, and Volume`: the Dynamo graph,
       whitepaper, and post-processing Power Query name, including the source
       spelling `Classfication`. It exports to
       `DYN Out - Material Classficatio`, the worksheet the v2 workbook
       queries read.
    2. `z_Project Material Takeoff`: fallback, pre-checked only when the
       Dynamo-named schedule is absent.
  - `2x Wood Wall Volume`
  - `Composite Deck Volume`

  Default matching ignores letter case and repeated spaces but not spelling.
  A schedule spelled `Material Classification, ...` is not pre-checked
  because its export worksheet name would not match the workbook's query.
  The user can still check any schedule manually.
- Export workbook selected by file picker. The picker states that its existing
  `DYN Out - ...` worksheets will be replaced. Both workbook pickers accept
  `.xlsx` and `.xlsm` files. For a disk-hosted model,
  the first picker opens in the model's local or central-model folder. Cloud
  models use `J:\Standards\910 Revit Support\KLAA Library`, falling back to
  the current user's local Windows profile folder when that location is
  unavailable. Server, detached, and unsaved models use the configured
  Carbon-folder fallback.
- Post-processing workbook selected by file picker. The second picker opens in
  the folder selected for the export workbook and states that the selected file
  will be refreshed and saved. It must be a different file from the export
  workbook and must be available for editing.

The tool prompts every run. It does not save paths or run an unattended job.

## Excel Contract

- Each selected schedule is exported to a worksheet named `DYN Out - <clean schedule title>`.
- Schedule title cleanup removes Dynamo-style text before `=` and `)` markers, trims whitespace, removes Excel-invalid sheet-name characters, and limits names to Excel's 31-character worksheet limit.
- Duplicate cleaned names receive a numeric suffix while staying within Excel's
  31-character worksheet-name limit.
- The post-processing workbook must contain a worksheet named `Export`.
- The `Export` worksheet has this chart contract:
  - Column A: stable category/source name.
  - Column B: required positive GWP value in `kgCO₂e`.
  - Column C: optional positive material-volume value in `CF`.
  - Columns D and E are not read by the command and may be removed.
- Column C support:
  - Present with at least one positive value: both charts are drawn; rows with
    a blank or invalid volume are skipped and reported individually.
  - Absent or blank in every row, as in the Dynamo-era
    `Revit Material and GWP Quantification Post-Processing_v2.xlsx` (Export
    `A1:B4` only): the GWP chart is drawn and placed alone. The report and a
    completion warning state that the Volume chart was skipped because the
    workbook has no column C volume data, and that upgrading to a template
    whose Export sheet provides column C draws it.
  - Present but with no positive values: the GWP chart is drawn alone; the
    report lists each skipped volume row and the warning names the cause.
  - GWP with no positive values still stops the command before any Revit
    change, whatever column C contains.

The GWP and material-volume charts independently skip and report rows with a
blank name or blank, nonnumeric, zero, negative, or non-finite value for their
own measure. A bad GWP value does not remove a valid material-volume slice, or
vice versa. Every valid row becomes a slice; the command does not group values
into `Other`. Display labels derive from column A with `GWP` removed. Source
names containing steel, concrete, wood, or mason use `#558ED5`, `#D9D9D9`,
`#9BBB59`, or `#7F7F7F` respectively. Other names receive a deterministic
fallback color from the built-in palette.

After Excel refresh and calculation, the command performs an informational
Material Accuracy check against the exact worksheet named `Post-Processing`
(case-insensitive) and cells `F41:F70`. It detects only actual Excel `#N/A`
error values, not text that resembles an error. The check never blocks chart
creation or update. A completed check with one or more errors lists every cell
in the pyRevit report and shows a warning after the report is written. If the
sheet or range cannot be checked, the report records that result and the user
is warned to review the Material Breakdown table in Excel.

## Model Changes

All Revit model writes occur inside one transaction named `Carbon GWP Pull - Update Managed Charts`.

It requires exactly one sheet named `SYNC TO CENTRAL`; it never creates a sheet
or guesses between duplicate names. The user must have that sheet open. On the
GWP chart's top-left is aligned to the unique titleblock's top-right. The
volume chart's top-left is aligned to the GWP chart's bottom-left. There is no
placement picker; both images are re-aligned to the titleblock on every run. A
dedicated Revit Extensible Storage marker identifies only each image created by
this tool; ambiguous or copied managed images stop the update rather than being
changed. If the titleblock or placement cannot be resolved, the transaction
stops with no fallback placement.

Each image is 7.875 × 4.75 inches or taller, with a white background and no
title. It has a fixed 4-inch doughnut, a 3/8-inch left margin, and a 3-inch
right-side legend column separated from the doughnut by 1/4 inch. The legend
shows a 0.25-inch solid color square, a semibold material name, and a regular
rounded-amount-and-percentage detail line. Its center shows the bold rounded
total centered between a 20pt semibold title above and a 20pt semibold unit
below: `Total GWP` or `Total Volume`. The value is 26pt bold. Text uses dark
charcoal Segoe UI, with 0.10 inches between each adjacent center-text layout
box. For each valid material beyond six,
the image grows 0.65 inch vertically while keeping the fixed doughnut and
legend vertically centered. The PNGs are saved beside the selected
post-processing workbook as `Carbon GWP Summary.png` and `Carbon Material
Volume Summary.png`; each successful render replaces those generated files.
They are also imported into the RVT, not linked. Each run writes the PNGs to a
new timestamped subfolder under `Carbon GWP Pull Charts` beside the selected
post-processing workbook, so it does not overwrite a user-created file or a
previous run's evidence.
Existing `Carbon Pie.JMP` parameter values are not read, changed, or cleared.

When the Volume chart is skipped, an existing managed Volume chart image is
not reloaded, moved, or deleted: the command never removes chart content
without fresh data to replace it. A read-only ownership check detects that
image; the report and completion warning then state that it was left
unchanged, still shows an earlier run's values, may be stale or overlap the
GWP chart, and can be deleted manually. Ambiguous managed Volume images are
reported the same way instead of stopping the GWP update.

The schedule export and Excel reads do not change the Revit model. Rendering
happens before the Revit transaction, so a render/import/reload failure leaves
the existing managed chart intact.

## Output

The pyRevit output window reports:

- Selected schedules.
- Export and post-processing workbook paths, plus confirmation that the
  post-processing workbook was saved after refresh and calculation.
- Exported worksheet names.
- Target sheet and whether each managed chart was created or updated.
- When the Volume chart is skipped: the reason, any existing managed Volume
  chart left unchanged, and skipped volume rows when column C has values.
- GWP and material-volume chart slices as row, source, material, and a
  two-decimal amount in the chart's native unit.
- Skipped Excel rows as row, source, material, and reason.
- Runtime errors.

## Limits and safeguards

- Requires Microsoft Excel COM interop on the Revit workstation.
- Uses the built-in Windows/.NET drawing APIs and Revit image APIs; it does not
  require additional Python packages.
- Requires the post-processing workbook formulas or macros to already produce the `Export` worksheet values after schedule export.
- All Excel access uses the shared `lib/excel_com.py` explicit façade. It uses
  the Excel PIA when available and public `IDispatch` invocation when Revit
  2025+ exposes a raw COM wrapper. This covers workbook lifecycle, worksheet
  collections, ranges, query tables, refreshes, links, and calculation without
  guessing whether a raw COM member is a property or method. Automation macros
  are force-disabled only while a workbook opens, then the prior setting is
  restored. The shared facade uses Office's documented force-disable value `3`,
  preserving the returned CLR enum type when present, without a separate
  `Office` assembly name lookup. Excel 4.0 macro prompts remain an Excel
  limitation; select trusted workbooks and do not enable any unexpected prompt.
- After a failed short-name Excel PIA lookup, the shared loader uses an already
  importable Excel namespace or validates and loads the installed Office 16 DCF
  PIA by file path. The legacy version 11 reference remains a last resort when
  the Office path is unavailable. This development change passed the disposable
  Excel COM smoke lifecycle on affected Revit 2025 and 2026 workstations on
  10.22.2026. Carbon workbook refresh and chart acceptance remain pending.
- Opens the post-processing workbook for editing and refuses an actual
  read-only open. It refreshes Power Query inputs from the selected export
  container, updates links, recalculates, reads `Export`, and explicitly saves
  the workbook so refreshed values remain visible after the command closes.
  Close(False) prevents a failed refresh, calculation, or read from saving
  partial work. It waits up to 60 seconds and stops rather than rendering a
  chart from still-refreshing
  (stale or temporary zero) values. Refresh, external-link update, or
  calculation errors also stop the command before it reads `Export` or changes
  Revit.
- Each chart supports at most 30 material rows. Reduce or group `Export` rows
  before rerunning when either chart exceeds that readable rendering limit.
- Does not validate that the exported schedule workbook and post-processing workbook are formula-linked correctly.
- Stops before Revit changes if the target sheet or `Export` worksheet is missing,
  if the target sheet is not active, or if the GWP chart has no positive
  values. Missing material-volume data skips only the Volume chart.
- Requires live Revit validation for image import, sheet placement, rerun reload,
  worksharing permissions, model reopening, and undo behavior.

## Validation evidence

- Static unit coverage verifies schedule/worksheet normalization, chart data
  parsing and geometry, workbook-control flow, writable post-processing save,
  macro-security handoff, PIA and
  raw-COM explicit-member dispatch, output-folder uniqueness, and command-path
  loading. The DevSandbox `Excel COM Smoke Test` is the required one-run live
  façade diagnostic before troubleshooting a Carbon workbook-specific failure.
- Static coverage does not validate Revit image import/reload, Excel COM refresh
  behavior, Power Query refresh, permissions, worksharing, sheet placement,
  undo, or the native dialogs.
- Before release acceptance, validate with a trusted `.xlsx` and `.xlsm`
  fixture: first run, rerun, no-data, same-workbook rejection, cancelled picker,
  A:B-only `Post-Processing_v2` workbook (GWP chart only, with and without an
  existing managed Volume chart), Dynamo-named schedule pre-check,
  workbook refresh failure, persisted post-processing values after Excel
  closes, read-only/locked file refusal, sheet placement, worksharing, undo,
  reopen, and
  keyboard use of the schedule selector.

## Tool version history

| Version | Main delivery | Date | Meaningful change | Git evidence |
| --- | --- | --- | --- | --- |
| `v0.0` | `0.0.6beta` | 09.15.2026 | First delivered DevSandbox workflow: export selected schedules to Excel and update Carbon Pie.JMP family parameters from Export values. | `300f8d4` |
| `v0.1` | `0.0.9` | 10.01.2026 | Delivered the revised DevSandbox workflow with managed GWP/material-volume charts, refresh guards, Material Accuracy reporting, and chart placement/retention safeguards. | `d7185d2` |
| `v1.0` | `0.0.10` | 10.05.2026 | Delivered production-panel promotion with explicit raw Excel COM support, refined refresh/workbook safeguards, chart placement, and retained generated PNGs. | `0dcb4d3`, `c7ca2f9` |
| `v1.1` | `0.0.13` | 10.22.2026 | Excel assembly compatibility and saving of successfully refreshed post-processing workbooks. | `2026d02`; main result tracked in delivery ledger. |
| `v1.2` | `Unreleased` | 12.14.2026 | Planned: draw the GWP chart alone for A:B-only post-processing templates and pre-check the Dynamo `Material Classfication, Area, and Volume` schedule before the `z_Project Material Takeoff` fallback. | `dev.carbon-template-compat` branch commit; pending next main delivery. |

Versions follow meaningful changes between adjacent mainline release snapshots,
including the listed version inputs. Earlier development iterations are grouped
into the first delivery; tab/panel moves, formatting, and metadata/documentation
changes do not create additional milestones. Dates use `MM.DD.YYYY`; released
rows use the main delivery date, and Unreleased rows use the latest meaningful
development change date.

Delivery note (10.22.2026): v1.1 includes the shared Excel compatibility fix.
Disposable smoke passes are recorded above; Carbon workflow acceptance remains pending.

## Extension release history

- `0.0.13-beta` - Excel compatibility and persisted post-processing refresh values; live Carbon acceptance pending.

- `0.0.10-beta` — Delivered the production-panel promotion and raw Excel COM
  compatibility changes. Live Revit/Excel acceptance remains separately
  required.
- `0.0.9-beta` — Delivered the revised DevSandbox chart workflow.

## Open questions

- Should a correctly spelled `Material Classification, Area, and Volume`
  schedule be pre-checked and exported under the workbook's expected
  `DYN Out - Material Classficatio` worksheet name? v1.2 does not alias
  spellings because that would silently rename an export worksheet.
- Should a stale managed Volume chart be removed automatically when the
  Volume chart is skipped? v1.2 leaves it and warns.
- Owner decisions raised by the Dynamo `v1.01.0` parity review and not
  changed here: the `Carbon Pie` family is no longer updated; schedule-title
  cleanup edge cases for `)` and `=`; remembering workbook paths between runs.

## Backlog

- Record representative live Revit and Excel acceptance evidence before any
  promotion beyond beta.
- Improve the shared schedule-selector behavior and keyboard focus treatment in
  a separately tested shared-UI change.

