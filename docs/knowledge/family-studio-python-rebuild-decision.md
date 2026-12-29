# Family Studio Python rebuild decision

> Status: **Accepted** by the repository owner on 2026-12-24. Owner: KL&A
> engineering, repository owner. Branch: `dev.family-studio` from
> `master-dev` at `00c8d6d`. This record supersedes the
> [compiled-WPF decision](compiled-wpf-decision.md) **for Family Studio only**.
> The compiled adapter (`src/KLCode.Wpf`) and Startup Importer are unaffected.
> Task status belongs to the [rebuild plan](../plans/family-studio-python-rebuild.md).

## Context

Family Studio V1 is a C# solution (`src/KLCode.FamilyStudio`) delivered as a
DevSandbox `.invokebutton`. Its SPEC (removed with V1 on 2026-12-29; read it
in Git at commit `7667be8`, path
`KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Family Studio.invokebutton/SPEC.md`)
describes a SQLite catalog of `.rfa` files, a compiled WPF browser, and
Load / Load & Place. It does not index `.rvt` content.

The owner's target scope is broader: a searchable, previewable replacement for
Revit's **Insert Views from File** and **Load Family** workflows, modeled on
commercial family-and-view browsers. It must:

- index families (`.rfa` folders, active project) and views, schedules, and
  sheets stored in library `.rvt` files;
- filter large item lists with a search bar plus category, name, parameter,
  and tag filters;
- show thumbnails and previews, and support custom thumbnails, tags,
  favorites, and recent items;
- load, place, duplicate, or rename family types, and copy selected views and
  schedules into the active model;
- follow the repository UI standard: start from
  `lib/GUI/_templates/KLCodeMainTemplate.xaml` and load `WPF_styles.xaml`
  through `my_WPF.add_wpf_resource()`, per the
  [design-system guide](../DESIGNSYSTEM.md).

The V1 delivery has outstanding costs:

- It requires one compiled binary per Revit runtime (`net48` for 2024,
  `net8.0-windows` for 2025+). Each must be built against installed Revit API
  assemblies and packaged separately.
- Live host acceptance has never been completed (see the
  [acceptance plan](../plans/compiled-tools-acceptance.md), CTA-003).
- The compiled palette has drifted from the legacy palette (recorded in the
  [2026-10-05 validation record](reviews/2026-10-05/validation-and-acceptance.md)).
- It uses a separate compiled control adapter instead of the shared
  IronPython UI standard.

## Decision

Rebuild Family Studio as a pure **IronPython pyRevit pushbutton**:

- Host-independent logic lives in `lib/family_studio/` with unit tests under
  `tests/`.
- Revit API work lives in thin adapters invoked from the command script, or
  through `ExternalEvent` from a modeless window.
- The UI is XAML derived from `KLCodeMainTemplate.xaml` and styled by the shared
  `WPF_styles.xaml` dictionary.
- SQLite is replaced. The catalog is built **in memory per session** from the
  folder the user selects, the way native Insert Views from File works.
  Per-user data (tags, favorites, recent items, custom thumbnails) is kept as
  versioned JSON in `%APPDATA%`. A persisted JSON index is a deferred option if
  scan time proves too slow.

Retire `src/KLCode.FamilyStudio` and the `.invokebutton` only after the Python
command reaches the parity defined in the plan.

> **Amended 2026-12-29 (owner):** V1 was retired early, before parity, once
> FSP-002 had proven the Python techniques. Its source, bundle, binaries, and
> live references were removed on `dev.family-studio`; dated history records
> were kept. DevSandbox on this branch has no Family Studio command until the
> Python pushbutton (FSP-008) lands. V1 remains readable in Git at `7667be8`.

## Alternatives considered

1. **Keep and extend the C# solution.** Rejected. It keeps the per-runtime build
   and packaging burden and the separate compiled UI adapter. It also leaves the
   unfinished host acceptance in place, and the new `.rvt` view scope would add
   more compiled surface.
2. **Python UI with a small C# helper assembly.** Rejected. It reintroduces
   per-runtime binaries, and no required capability needs compiled code:
   background document open, element copy, image export, `ExternalEvent`, and
   WPF are all reachable from IronPython.
3. **pyRevit CPython engine.** Rejected. WPF hosting under CPython is less mature
   in pyRevit, and the repository's command engine standard is IronPython.
4. **Pure IronPython with a JSON index.** Selected.

## Rationale

- **One UI standard.** The shared template, dictionary, and `my_WPF` loader are
  IronPython assets, so the new window consumes them directly with no second
  palette to keep in sync.
- **Simpler deployment.** One source tree runs on every Revit version the
  installed pyRevit supports, and it ships through the normal extension update.
- **Repository fit.** It follows the thin-adapter / `lib/` split in the
  [Python and pyRevit guide](python-pyrevit.md), with ordinary `SPEC.md` and
  `bundle.yaml` governance.
- **Performance is bound by Revit, not the language.** The slow operations are
  opening documents and exporting images, which cost the same from any
  language. In-memory filtering of thousands of index entries is fast in
  IronPython.
- **No database is needed.** IronPython has no `sqlite3` module. The session
  catalog lives in memory. The only persisted data is small per-user JSON
  (tags, favorites, recent items, custom thumbnails), written atomically.

## Consequences

- **New command bundle.** A new `Family Studio.pushbutton` replaces the
  `.invokebutton` (removed early on 2026-12-29; see the amendment above). It keeps tool ID `devsandbox.family-studio` and
  records the bundle change as a path alias, following
  [TOOL_VERSIONING.md](../../docs.ai/TOOL_VERSIONING.md).
- **Retirement work** (done 2026-12-29). These were removed or updated as described in the plan:
  `src/KLCode.FamilyStudio`, the bundle `bin` artifacts,
  `tests/compiled_command_bundles_test.py` expectations, `startup.py`
  database selection, `lib/ui_gallery/launchers.py`, the DevSandbox
  `bundle.yaml` layout, the README, and the compiled-window rows in the
  design-system guide.
- **No data migration.** Existing per-user SQLite catalogs are DevSandbox data,
  so they are not migrated. Users rebuild their catalog with Refresh Library.
- **Reused designs.** V1 behaviors worth keeping are ported as Python and tests,
  not discarded: scoped missing-file reconciliation, symlink and reparse-point
  rejection, overlapping-root deduplication, SHA-256 duplicate and variant
  flags, and the strict `LoadFamily` acceptance rule.
- **Acceptance plan.** CTA-003 in the
  [acceptance plan](../plans/compiled-tools-acceptance.md) is superseded by the
  rebuild plan's acceptance task. CTA-004 (Startup Importer) is unchanged.
- **Code constraints.** Command code stays Python 2.7 / IronPython-compatible,
  with no f-strings, annotations, or CPython-only packages.

## Revisit triggers

- A required capability proves unreachable or unacceptably slow from IronPython
  in the feasibility spike (plan task FSP-002).
- pyRevit drops or materially changes IronPython support.
- The catalog grows to a size where JSON load or search time is noticeable in
  normal use. Then consider sharded indexes before considering a database.
