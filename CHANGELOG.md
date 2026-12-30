# KL&A Tools Release History

This is the canonical release record for KL&A Tools. Each controlled `master-dev` to
`main` release records the version, channel, tested Revit range, affected
tools, user-facing changes, known limits, and rollback tag.

This changelog is the concise extension-release summary. Detailed independent
command histories are kept in each command's `SPEC.md`, using the
[`docs.ai/releasing/tool-version-delivery-ledger.md`](docs.ai/releasing/tool-version-delivery-ledger.md)
release boundaries.

## Unreleased

Development is underway for `0.0.15-dev`. The latest published release is
`0.0.14-beta`.

## 0.0.14 - 2026-12-04

- **Channel:** Beta
- **Tag:** `v0.0.14-beta`
- **Tested Revit range:** No new exact-version live Revit claim. The owner
  reported a passing Manage Keynotes test without recording the host and
  scenarios. The pyRevit deployment baseline is `6.5.3.26176`.
- **Production installation:** On December 4, the release owner confirmed that
  About KL&A Tools showed `0.0.14-beta`, a release date of December 4, 2026,
  and metadata source commit `bf678dd` from the production extension path.

### Added

- Manage Keynotes v1.0 in Core Tools can browse, search, edit, import, export,
  and reload project keynotes and place keynote tags. It ships English window
  resources and fallback styling for the pyRevit deployment baseline.

### Changed

- UI Gallery v0.5 lists the three Manage Keynotes windows as
  host-dependent entries. Open them through Manage Keynotes in the active project.
- The README expands contributor and command guidance, and the design-system
  review records existing dialog and styling findings.

### Known limits

- Representative live tests with local and shared network keynote files,
  including conversion, backups, tag placement, and two-session locking,
  remain pending. Autodesk Construction Cloud is outside first-release acceptance.
- Converting two files with the same basename can replace the earlier
  conversion backup.
- The documented prior beta limits remain open.

**Rollback tag:** `v0.0.13-beta`

## 0.0.13 - 2026-10-22

- **Channel:** Beta
- **Tag:** `v0.0.13-beta`
- **Tested Revit range:** Existing SPEC evidence records disposable Excel COM smoke passes on affected Revit 2025 and 2026 hosts on October 22. No new live Revit claim from release preparation.

### Changed

- Carbon GWP Pull v1.1 refreshes and saves the post-processing workbook, refuses read-only opens, and stops on refresh/save failures.
- Shared Excel compatibility reuses loaded interop or validates an Office 16 DLL before legacy fallback and preserves macro-security typing. Also delivered in Concrete Mix Header v0.2 and Steel PSF v0.6.
- Excel COM Smoke Test v0.2 adds script/helper identity and assembly/startup diagnostics.
- Documentation separates active plans, durable knowledge, and dated review evidence.

### Known limits

- Carbon workbook refresh, persisted values, chart placement, transactions, undo, and reopening require representative live acceptance. Concrete Mix Header and Steel PSF business workflows remain unaccepted.
- Existing beta live-validation limits remain open. About/loaded-path verification pending.

**Rollback tag:** `v0.0.12-beta`

## 0.0.12 - 2026-10-13

- **Channel:** Beta
- **Tag:** `v0.0.12-beta`
- **Tested Revit range:** No new live Revit or Excel claim. The changed revision
  schedule report and Excel diagnostic have host-independent validation only.

### Changed

- Hide/Unhide Revision Clouds now lists only selected sheets whose revision
  schedule changed, with the revisions added or removed on each sheet. It
  reports additional-revision edits separately and identifies sheets whose
  schedule state could not be read.
- Excel COM Smoke Test now reports the first Excel interop assembly lookup
  error and the identity and path of a loaded Excel interop assembly.
- Release support and contributor documents have been reorganized under
  `docs.ai/` and `docs/`; the metadata audit follows the new ledger location.

### Known limits

- The revision schedule report and Excel diagnostics still need acceptance in
  the intended Revit and Excel hosts. Static checks do not establish titleblock
  display, Revit transaction behavior, Excel COM loading, or cleanup in a live run.
- Previously documented live acceptance limits for the 0.0.11-beta workflows
  remain open.

**Rollback tag:** `v0.0.11-beta`

## 0.0.11 - 2026-10-12

- **Channel:** Beta
- **Tag:** `v0.0.11-beta`
- **Tested Revit range:** No new live Revit claim. The changed command workflows
  and dialogs have host-independent tests, but their current Revit/pyRevit
  behavior has not been accepted in a representative live model.

### Changed

- Find and Replace in Views and Sheets now use the promoted Core workflows with
  case conversion, unchecked pickers without element IDs, exact-value rename
  handling, and results shown in the dialog.
- Beam Reaction Declutter adds active-view and selected-sheet Move scopes,
  same-beam collision handling, bounded moves, and safer transaction outcomes.
- ViewRange refines the editor's headings, sizing, alignment, and spacing.
- UI Gallery previews the current Views and Sheets dialogs and labels the prior
  forms as legacy previews.
- Release checks now cover both ribbon layouts and report version/build metadata
  provenance more clearly in About KL&A Tools.

### Known limits

- The changed rename and decluttering transactions, ViewRange UI, and UI Gallery
  previews still need live Revit acceptance. Beam Reaction Declutter remains a
  DevSandbox prototype; pinned tags and unsupported references stay unchanged.
- Carbon GWP Pull still requires trusted Excel workbooks and Excel COM interop.
  This release makes no new Excel acceptance claim.
- Static checks do not validate model transactions, worksharing, undo, dialog
  rendering, Excel refresh, or behavior after reopening a model.

**Rollback tag:** `v0.0.10-beta`

## 0.0.10 - 2026-10-05

- **Channel:** Beta
- **Tag:** `v0.0.10-beta`
- **Tested Revit range:** No new live Revit claim. Carbon GWP Pull and Hide
  Engineering Notes retain their documented live Revit and Excel acceptance
  boundaries; their deterministic behavior is covered by the static suite.

### Changed

- Carbon GWP Pull is now a KL&A Tools-panel beta command with explicit Excel
  PIA/IDispatch compatibility for raw COM wrappers, guarded workbook refresh
  and calculation, and retained chart-render evidence.
- Hide Engineering Notes now supports additional placed view types and
  dependent views, and reports changed, already-correct, skipped, and failed
  results from its plain pushbutton workflow.

### Fixed

- Release checks now resolve the shipped `KL&A Tools.tab` command bundles.

### Known limits

- Carbon GWP Pull requires Microsoft Excel COM interop and trusted,
  formula-linked `.xlsx` or `.xlsm` workbooks.
- Static checks do not validate Revit transactions, native dialogs, Excel
  refresh behavior, image import, sheet placement, worksharing, undo, or
  model reopening.

**Rollback tag:** `v0.0.9-beta`

## 0.0.9 - 2026-10-01

- **Channel:** Beta
- **Tag:** `v0.0.9-beta`
- **Tested Revit range:** No new live Revit claim. Carbon GWP Pull is a beta
  workflow in DevSandbox; its deterministic logic is covered by the
  static test suite.

### Added

- Carbon GWP Pull now renders and places managed GWP and material-volume
  doughnut charts from the selected post-processing workbook's `Export` sheet.
- The command reports every chart slice and independently identifies invalid
  GWP or volume rows without discarding valid values for the other chart.
- An informational Material Accuracy check reports actual Excel `#N/A` cells
  in the post-processing workbook without blocking chart creation.

### Fixed

- Carbon GWP Pull command tests now load the current KL&A Tools source bundle.

### Known limits

- Carbon GWP Pull requires Microsoft Excel COM interop and trusted,
  formula-linked `.xlsx` or `.xlsm` workbooks.
- Live Revit acceptance remains required for image import, sheet placement,
  rerun reload, worksharing permissions, model reopening, and undo behavior.

**Rollback tag:** `v0.0.8-beta`

## 0.0.8 - 2026-09-28

- **Channel:** Beta
- **Tag:** `v0.0.8-beta`
- **Tested Revit range:** No new live Revit claim. This release adds a
  host-independent packaging-path regression check; DevSandbox tools remain
  beta development content.

### Fixed

- Family Studio and Startup Importer now preload their managed dependencies
  from the ribbon-tab folder actually present in the extension. This supports
  both the development `KL&A Tools_dev.tab` layout and the distributed
  `KL&A Tools.tab` layout, preventing missing-dependency messages in the
  installed release.

### Known limits

- Family Studio and Startup Importer remain DevSandbox beta tools and require
  their documented live-Revit acceptance before promotion beyond DevSandbox.

**Rollback tag:** `v0.0.7-beta`

## 0.0.7 - 2026-09-28

- **Channel:** Beta
- **Tag:** `v0.0.7-beta`
- **Tested Revit range:** Revision workflows have owner-confirmed live Revit
verification. No extension-wide Revit-version claim is made; DevSandbox tools
remain beta development content.

### Added

- Revision Cloud Finder and Hide/Unhide Revision Clouds workflows in Core
  Tools, including sheet and placed-view cloud handling.
- DevSandbox beta workflows for Family Studio, Startup Importer, and Beam
  Reaction Declutter.

### Changed

- Revision schedule actions use clearer toggle labels and the consolidated
  Revision pulldown layout.

### Fixed

- Release checks now follow the final `KL&A Tools.tab` name and exclude
  compiled WPF source windows from the pyRevit-only UI Gallery launcher set.

### Known limits

- Family Studio, Startup Importer, and Beam Reaction Declutter remain
  DevSandbox beta tools; they are not promoted as stable commands by this
  release.

**Rollback tag:** `v0.0.6beta`

## 0.0.6beta - 2026-09-15

- **Channel:** Beta
- **Tag:** `v0.0.6beta`
- **Tested Revit range:** Historical evidence predates this changelog; consult
the affected command `SPEC.md` files before claiming compatibility.

This is the baseline record created when the formal changelog was adopted.
Earlier release details remain in Git history and existing documentation.
