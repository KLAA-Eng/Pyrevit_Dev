# Family Studio Python rebuild

- Task authority: this plan; no separate tracker is selected.
- Responsible team: KL&A engineering. Execution: repository owner with an AI
  assistant.
- Established: 2026-12-24 on `dev.family-studio` from `master-dev`
  `00c8d6d`.
- State: **Accepted 2026-12-24.** FSP-001 and FSP-002 done; FSP-003
  locally verified. FSP-011 was applied early on 2026-12-29 (`b8dfc1c`) and
  reverted on 2026-12-30 by owner direction, because `master-dev` UI work
  (#29) builds on the C# window; V1 now retires after parity as planned.
- Decision: [Family Studio Python rebuild decision](../knowledge/family-studio-python-rebuild-decision.md)
  (Accepted).

## Goal and scope

Replace the C# Family Studio V1 with an IronPython pyRevit command. It is a
searchable, previewable browser for families and for views, schedules, and
sheets in library `.rvt` files, and it transfers the selected items into the
active model.

The behavior contract will live in the new command's adjacent `SPEC.md`
(task FSP-008). Until then, the current
[V1 SPEC](<../../KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Family Studio.invokebutton/SPEC.md>)
remains the parity reference.

**In scope**

- Library roots containing `.rfa` folders and library `.rvt` files.
- Families stored inside library `.rvt` files, as well as `.rfa` files. The
  FSP-002 baseline library holds 354 families, mostly detail items.
- Family items from the active project.
- Search across name, category, type, parameter, and tag, with faceted filters.
- Thumbnails, a selected-item preview, and details.
- Tags, custom thumbnails, favorites, and recent items.
- Multi-select checkbox transfer (the Insert Views from File analog).
- Load, Load & Place, Duplicate type, and Rename type.
- Copying drafting views, legends, schedules, and sheets, with duplicate-type
  handling reported.

**Out of scope for this effort**

- Editing or saving library source files.
- Transferring model-dependent views (plans, sections, 3D) as model content.
- Vendor content integration.
- Shared multi-user curation or approval workflows.
- Translations beyond the English locale fallback.

**Design principle: adapt to the library, not a convention** (owner direction,
2026-12-24). Search, filters, and grouping work on whatever names, categories,
sheets, and parameters a library file contains. Nothing depends on KL&A's
current naming conventions, which may change. Convention-specific behavior,
such as hiding housekeeping items (for example `z_` names) or grouping drafting
views by the library sheet they are placed on, is offered only as an optional
user setting and is never built in.

**Transfer rules (owner decisions, 2026-12-24):**

- Name clashes: a copied view, legend, schedule, sheet number, or reference plane whose name already exists gets " copy1"; the number keeps increasing on later imports (" copy2", ...).
- Sheets import apples-to-apples: titleblock, sheet annotations, and every drafting view, legend, and schedule placed at the same location, with the same viewport type and detail number as the library.
- One import is one undo.
- View tabs Revit opens for imported views are closed automatically.
- Double-click in the results list never transfers, loads, or opens anything; at most it previews.
- Pasted content takes the destination project's line-weight table (normal Revit behavior; office projects share the library template).

**UI standard:** start from `lib/GUI/_templates/KLCodeMainTemplate.xaml`, load
`WPF_styles.xaml` through `my_WPF.add_wpf_resource()`, and use the shared filter
field, list, checkbox, button, header, and close styles. Any local override is
documented under "Local GUI Overrides" in the
[design-system guide](../DESIGNSYSTEM.md).

## Owner questions (all answered 2026-12-24)

1. Where do library roots live (local, network share, ACC/BIM 360), and should
   the index be per-user (`%APPDATA%`) or shared beside the library?
   **Answered 2026-12-24:** libraries are on the KL&A shared server. Family
   Studio prompts the user for the directory holding the library `.rvt` or
   `.rfa` files; library locations are not hard-coded or preconfigured.
   **Index: no persisted catalog for now.** Each session prompts for a folder,
   scans it on demand, and holds the catalog in memory, the way native
   Insert Views from File behaves. Previews are rendered on demand for the
   selected item rather than exported for every item up front. A persisted
   index (shared beside the library or per user) is a deferred option if scan
   time proves too slow in FSP-002 or FSP-010. Tags, favorites, recent items,
   and custom thumbnails still persist per user in `%APPDATA%`, keyed by
   library file path plus item identity.
   **Amended 2026-12-30:** FSP-006 measured 0.4–4 s per family to read an
   `.rfa`'s category, types, and parameters from the shared server (Part Atom,
   without opening the family). The owner chose a per-user family details
   cache in `%LOCALAPPDATA%`, keyed by file path, size, and last-write time.
   Families are listed instantly from the scan; details are read on selection
   and cached, so later sessions show them at once. Library `.rvt` content and
   previews are still read per session.
2. Which Revit versions must be supported at acceptance (2024, 2025, 2026,
   2027)?
   **Answered 2026-12-24:** Revit 2024, 2025, 2026, and 2027. The server keeps
   a separate library per Revit version, and the user is responsible for
   choosing the one that matches their running Revit. Family Studio reads each
   selected file's saved version *before* opening it (`BasicFileInfo.Extract`;
   check the member's availability across 2024–2027 in FSP-002) and tells the
   user when it does not match the running Revit:
   - **Newer than the running Revit:** the file is not opened, because Revit
     cannot open it. A message names both versions.
   - **Older than the running Revit:** a warning names both versions and
     explains that Revit must upgrade the file in memory, which is slower. The
     source file is never saved. The user chooses Continue or Cancel.
   - **`.rfa` folders with mixed versions:** each mismatched item is flagged in
     the results list with its saved version, and a summary appears in the
     status bar.
   - **Matching version:** opens with no message.
   Owner confirmed all four behaviors on 2026-12-24.
   FSP-010 live acceptance runs in all four versions.
3. Which library `.rvt` files and `.rfa` folders can serve as non-confidential
   test fixtures?
   **Answered 2026-12-24:** the owner will save a full, untrimmed copy of the
   production library to their local desktop, so testing matches real use. The
   owner supplies its location only when sandbox testing (FSP-002) needs it.
   Fixtures stay out of Git. Review records describe the library generically
   rather than recording workstation paths. Because the copy is untrimmed,
   screenshots and evidence in committed review records must not show
   confidential content; the owner reviews them before commit.
4. Should the window be a modeless window or a pyRevit dockable pane? This
   depends on FSP-002 results and the installed pyRevit version.
   **Answered 2026-12-24:** a modeless floating window launched from the ribbon
   button. It uses the full `KLCodeMainTemplate.xaml` chrome and runs Revit
   actions through `ExternalEvent`. A dockable pane is deferred: window logic
   stays in a host-independent view-model so a pane could be added later.

## Task ledger

States: Not started / In progress / Implemented / Locally verified / Live
accepted.

| ID | Delivered evidence / completion condition | Blockers | State |
| --- | --- | --- | --- |
| FSP-001 | Decision and this plan accepted by the owner. Indexes updated: plans README, knowledge README, docs.ai README. CTA-003 marked superseded in the acceptance plan. Open questions answered. V1 declared archived (frozen in place) with the [inventory](#appendix-a-v1-archive-and-retirement-inventory) accepted. | None | **Done 2026-12-24**: owner accepted in session; indexes, CTA-003, and the compiled-WPF successor note updated in the FSP-001 commit |
| FSP-002 | Feasibility spike in DevSandbox, recorded as a dated review. In installed Revit and pyRevit (versions recorded), confirm: background `OpenDocumentFile` of a library `.rvt`; view, schedule, and sheet enumeration; `ImageExportOptions` thumbnails; `CopyElements` of a drafting view and a schedule into the active document; `LoadFamily` plus `PromptForFamilyInstancePlacement`; `BasicFileInfo.Extract` version reading across 2024–2027; a modeless window driving `ExternalEvent`; timing for opening a file, listing items, and rendering a single preview. | FSP-001; owner runs Revit | **Done 2026-12-30**: passed in Revit 2024.3.6, 2025.5.1, 2026.5.1, and 2027.4; [review record](../knowledge/reviews/family-studio/2026-12-30-fsp-002-feasibility-spike.md) |
| FSP-003 | `lib/family_studio/` core with no Revit imports: item models (family, type, view, schedule, sheet), in-memory session catalog, and a per-user JSON store for tags, favorites, recent items, and custom thumbnails (atomic write, schema version). The store's keys survive a re-scan. Unit tests pass. | FSP-001 | Locally verified 2026-12-24 under CPython (`tests/family_studio_core_test.py`, 30 tests; full suite 290 OK). IronPython import check in Revit pending with FSP-006 |
| FSP-004 | Folder scanner ported from V1 to Python: deterministic ordering, `.rvt`/`.rfa` discovery under the chosen folder, symlink and reparse-point rejection, per-file failure containment, SHA-256 duplicate and variant detection. V1's persisted change detection and reconciliation are deferred with the persisted index. Relevant V1 test cases pass. | FSP-003 | Locally verified 2026-12-30: `lib/family_studio/scanner.py` with `tests/family_studio_scanner_test.py` (26 tests, including the ported V1 scanner and duplicate cases). Additions beyond V1: `.rvt` discovery, Revit backup copies (`Name.0001.rfa`) skipped and counted, type catalogs noted from the same folder listing, and hashing limited to files whose size matches another file. IronPython (.NET backend) verified in Revit 2024.3.6 (.NET Framework 4.8) and 2026.5.1 (.NET 10) on the desktop library copy: identical results, no issues, scans under 0.04 s, and only same-size files hashed. Server timing belongs to FSP-010 |
| FSP-005 | Search and filter engine: tokenized match over name, category, type, parameter, and tag; facet counts; duplicate and variant flags; bounded result sets. Unit tests pass. | FSP-003 | Locally verified 2026-12-30: `lib/family_studio/search.py` with `tests/family_studio_search_test.py` (31 tests). Every typed word must match some field (quoted phrases stay together); name matches rank first; results report which type, parameter, category, or tag matched; facets for kind, category, source file, saved version, and tag, each counted with the other filters applied; type, parameter, favorites, and duplicates filters; results capped at 500 by default. Pure Python, so no Revit run is needed |
| FSP-006 | Revit adapters: `.rfa` metadata and preview extraction, library `.rvt` item extraction with thumbnails, `BasicFileInfo` version checks, an upgraded-copy cache for older files, and the Refresh Library orchestration with cancel and progress. Transfer services: load, place, duplicate or rename type, and copy views and schedules with a duplicate-types handler. Every model write runs in one named transaction. Background opens handle Revit failures and warnings automatically (logged, never a blocking dialog). FSP-002 found that an upgrade-on-open warnings dialog blocks the script until dismissed. Transfer techniques proven in FSP-002 test 04 (Revit 2024): (1) drafting views and legends are copied together with their owned elements in ONE document-to-document copy (a view-then-contents copy creates a second view); (2) legend reference planes arrive as model planes and are re-created as view-specific planes; (3) sheets are assembled in two committed phases inside one TransactionGroup (copy views, then create the sheet, copy sheet-owned elements, and place viewports/schedules at library coordinates with viewport type, rotation, detail number, and label offset), because Viewport.Create returns None for a view created in the same transaction; (4) a failures preprocessor records warnings and rolls back errors so no Revit failure dialog appears; (5) every Commit status is checked and a failed phase rolls back the whole group; (6) Revit opens a tab for each created view after the command returns, so a one-shot Idling handler closes tabs the import opened: it uses `UIDocument.RequestViewChange` to leave an imported active view (setting `ActiveView` during Idling throws "temporarily disabled"), closes each other imported tab in its own try block, and unsubscribes once none remain (verified: all tabs closed by the second idle tick). Name clashes use `lib/family_studio/naming.py` (" copy1", " copy2", ...). Family techniques proven in FSP-002 test 05 (Revit 2024 and 2026): (7) a same-named `.txt` type catalog beside the picked `.rfa` (any folder: local, mapped, or UNC) is read with `lib/family_studio/type_catalog.py`; every type is browsable with all catalog columns as a properties preview, and only picked types load via `LoadFamilySymbol`; (8) types already in the project are reused, never reloaded (`partition_new_types`, case-insensitive: `W12x26` matches `W12X26`); (9) the project family a file would reload is found by Revit's own rule, same name and category (`find_loaded_family`); load-then-roll-back returns a temporary replacement element in Revit 2026 and took about 7.7 s; (10) when a load would replace an existing family definition, show native Revit's three choices (overwrite version / overwrite version and parameter values / Cancel, Cancel default; owner decision 2026-12-30), asked once per operation from `IFamilyLoadOptions`; Cancel ends the whole operation as in native Revit, so nothing loads or is offered for placement; no extra 'add types without replacing the definition' choice (owner decision 2026-12-30: overwrite already loads only new types and keeps existing type values); verified in Revit 2027 with C Shapes; replacing a definition can give the family a new element id (seen in 2024), so reused types are re-read afterwards; (11) use `ElementId.Value`, because `IntegerValue` was removed in Revit 2026. (12) a picked type that already exists in ANOTHER family of the same category (for example `W6x16` in `W Shapes` and in `W Shapes - Copy`, which Revit treats as separate families because the file names differ) triggers one prompt: Use the existing types (default) / Load anyway as a separate family / Cancel (owner decision 2026-12-30; `find_types_in_other_families`). Placement lists show Family : Type. | FSP-002, FSP-003 | Stage 1 (reading the library) implemented 2026-12-30 and checked in Revit 2026.5.1: `refresh.py` (host-independent, tested with a fake host), `revit_library.py` (Revit host), `part_atom.py`, `details_cache.py`, `upgrade_cache.py`. Results: a matching library listed 1,066 items in 4.6-8.8 s; 105 server families listed in 1.3-1.5 s; Part Atom read details in 0.5-1.9 s per family and the cache served them in the next session; older libraries upgraded once (2025: 46 s, 2024: 262 s) and then opened from the local upgraded copy (about 83 MB each) in 4.8-7.9 s; 2027 blocked without a prompt. Findings: Part Atom reports the running Revit, not the saved version, so family versions always come from `BasicFileInfo`; IronPython's json needs `ensure_ascii=False` for non-ASCII values. No dialogs or failures occurred during the 2024 and 2025 upgrades, so the automatic handling is in place but not yet exercised. Stage 2 (previews) implemented 2026-12-30 and checked in Revit 2026.5.1: `previews.py` (host-independent: document pool, preview store, schedule tables, family preview rules) and `revit_previews.py`. Refresh keeps read libraries open in a pool of two, so previews do not reopen them. Results: drafting view 0.15 s, sheet 0.6 s, schedules read as tables in 0.06-0.27 s, `.rfa` families 0.7-1.8 s from the server, a legend 0.2 s, a detail component from a library 0.1 s, a tag explained instead of previewed, and every repeat request served from memory. Finding: title-block style schedules (for example design criteria) keep their content in the header section with merged cells, so the table reads the whole header (up to 150 rows; a 92-row design criteria schedule read in 0.3 s) with merged cells and skips hidden columns. Not yet exercised: Revit 2024 (.NET Framework). Stage 3 (family loading) implemented 2026-12-30 and checked in Revit 2026.5.1: `loading.py` (host-independent load decisions and type-name rules) and `revit_loading.py` (load, place, duplicate and rename type). Results: catalog loads took 2.6-2.8 s from the server and loaded only types not already in the family (case-insensitive); when every pick was present nothing loaded (1.4-1.8 s) and the types were offered for placement; a type found in another family of the category raised the Type Already Exists prompt and Use the existing types loaded only the rest; Cancel on Family Already Exists loaded nothing; a family inside a library loaded in 1.2 s from the open library; duplicate (" copy1" suggested) and rename type worked; each operation is one named "Family Studio: ..." undo entry; no warnings or errors. Finding: Revit asks Family Already Exists only when the file differs from the loaded family; when it matches, new types are added without asking (as in native Revit). Stage 4 (view copying) implemented 2026-12-30 and checked in Revit 2026.5.1: `copying.py` (host-independent phase order, one-undo rules, view reuse across picked sheets, and the tab closer rules) and `revit_copying.py`. Results: a schedule, two drafting views, a legend, and a sheet inserted in 7.3 s as one "Family Studio: Insert 5 items" undo entry; a view picked on its own and shown on the picked sheet was copied once and reused; name clashes became " copy1" (a view and a sheet number); the sheet matched the library; the tab closer closed the 10 opened tabs and left the imported active view by request in 7 idle ticks; no errors. Finding: Revit can still rename a clashing family type brought in with a sheet ("... Elevation 2" to "... Elevation 3") even with the keep-project-types handler; it is logged as a warning, never a dialog. Stages 2-4 also checked in Revit 2024.3.6 (.NET Framework 4.8) on 2026-12-30 with no errors: schedule table 0.9 s, drafting view 0.1 s, `.rfa` preview 1.3 s; two catalog types loaded in 4.5 s and placed; a sheet and a drafting view inserted in 7.4 s with the tabs closed. **Done 2026-12-30**; Revit 2025 and 2027 are covered by FSP-010 acceptance |
| FSP-007 | Modeless WPF window from `KLCodeMainTemplate.xaml` containing: folder prompt, the name of each library file being opened or scanned shown in the window so the user can verify it (owner request 2026-12-30), version-mismatch messages (Cancel is the default for older libraries), double-click in the results list never transfers, loads, or opens anything and at most previews (owner rule 2026-12-24), placement checks that the active view can host the family first and explains why not (FSP-002: placing a beam from a view that cannot host it raised "The command to place an instance of this family is disabled"), Families/Views toggle, search field, facets, thumbnail/checkbox result list, preview and detail pane, action buttons, progress/status, `ExternalEvent` dispatcher. Window logic stays in a view-model helper with tests. The window is registered in the UI Gallery, and the design-system guide is updated. | FSP-005, FSP-006 | In progress. Owner direction 2026-12-30: the current shared WPF design system supersedes the C# window design and this row's `KLCodeMainTemplate.xaml` reference (that template and `WPF_styles.xaml` no longer exist); the window is built from the shared Review template layout with `klc` components, `window_chrome.load_window`, and the shared dialogs (Action Choice, Selection, Text Entry, Message), and the C# window serves only as a feature checklist. Checkpoint 1 (2026-12-30, Revit 2026.5.1): `window_model.py` (state and rules, tested), `dispatch.py` (ExternalEvent work queue, tested), `FamilyStudioWindow.xaml`, and `revit_window.py` opened from a local launcher; refresh named each file in the status line, search, filters, modes, checks, previews, and a catalog load worked with no errors; catalog types already in the project are shown disabled in the type picker. Remaining: owner exploration, Load and Place and Insert from the window, UI Gallery registration, and the design-system guide update |
| FSP-008 | New `Family Studio.pushbutton` in DevSandbox: `script.py` (`__title__`, `__version__` only), `bundle.yaml` (title, author, versioned tooltip), icon, and `SPEC.md` from the template with the tool ID, path aliases, version inputs, and history. It sits beside the existing invokebutton during parity. | FSP-007 | Locally verified 2026-12-30: `Family Studio Python.pushbutton` (title "Family Studio (Python)" during parity, because the pulldown layout needs a folder name distinct from the V1 `Family Studio.invokebutton`; it becomes `Family Studio.pushbutton` at FSP-011) with a thin `script.py`, `bundle.yaml` (persistent engine, Revit 2024-2027, `v0.1` Unreleased), the V1 icon, and `SPEC.md` sharing tool ID `devsandbox.family-studio`; added to the Prototypes layout and the README command table. `check_tool_metadata.py`: 34 bundles, 0 errors; full suite OK. Live click from the ribbon pending |
| FSP-009 | Local verification: full Python test suite and repository checks pass; `git diff` reviewed; review record filed under `docs/knowledge/reviews/`. | FSP-008 | Not started |
| FSP-010 | Live Revit acceptance in each required version: open, search, filter, preview, refresh with cancel, load/place cancellation, view and schedule copy, duplicate-type reporting, transaction rollback, 100% and high-DPI rendering, keyboard focus, Close. Library access timed three ways: local copy (FSP-002 baseline 5.9 s for a matching library), shared server over a direct connection, and shared server over VPN. Screenshots and results recorded. | FSP-009; owner hosts and fixtures | Not started |
| FSP-011 | Retirement after FSP-010: apply every **Remove** and **Update** row in [Appendix A](#appendix-a-v1-archive-and-retirement-inventory), and tag **Preserve** rows as historical. Re-run the reference scan (`git grep -i "familystudio\|family studio\|family_studio"`) to confirm that only Preserve rows and the new Python command still match. Keep `src/KLCode.Wpf` for Startup Importer. | FSP-010; owner approval | Not started (early removal `b8dfc1c` reverted 2026-12-30; re-scan Appendix A, which must now also cover the #29 compiled smoke test, UI Gallery caller/window entries, and validation script) |
| FSP-012 | PR from the topic branch into `master-dev` with the decision, SPEC, tests, review record, and acceptance evidence. A technical owner or backup reviewer merges it. | FSP-011 | Not started |

FSP-002 and FSP-003 run in parallel (owner direction, 2026-12-24). FSP-002
scripts live in a private, local-only pyRevit extension outside the repository,
so throwaway spike buttons carry no SPEC or bundle governance; only the dated
review record of their results is committed. FSP-004 and FSP-005 can proceed in
parallel after FSP-003. FSP-006 must wait for the FSP-002 findings.

## Verification and recovery

- Run the focused `tests/` modules for `lib/family_studio` after each core task,
  then the full suite before FSP-009.
- Live mutation tests use disposable projects only. Library source files are
  opened read-only and never saved.
- The V1 invokebutton stays in place until FSP-011, so DevSandbox always has a
  working Family Studio path. Rolling back the effort means reverting the topic
  branch. The V1 source is untouched until retirement.
- Release gates are those in [RELEASING.md](../../docs.ai/RELEASING.md). This plan
  does not authorize release or promotion beyond DevSandbox.

## Appendix A: V1 archive and retirement inventory

V1 is **archived by freezing it in place**. Its source, bundle, and binaries
stay where they are and are not edited during the rebuild. Moving them now
would break `startup.py`, two test suites, and the UI Gallery launcher while
the V1 button is still the working fallback. This inventory was captured
2026-12-24 at `00c8d6d` by scanning tracked files and references. Re-scan
before acting on it.

Dispositions:

- **Remove**: delete in FSP-011.
- **Update**: edit to drop V1 references in FSP-011.
- **Preserve**: dated evidence or history. It is never deleted; tag it as
  superseded where the docs governance requires.

### A.1 V1 source: `src/KLCode.FamilyStudio/` (58 tracked files)

| Path | Contents | Disposition | Port to Python first? |
| --- | --- | --- | --- |
| `KLCode.FamilyStudio.sln`, `Directory.Build.props`, `Directory.Build.targets`, `DEPENDENCIES.md`, `README.md` | Solution and build configuration | Remove | No |
| `App/KLCode.FamilyStudio.Indexer/` (6) | Filesystem indexer CLI | Remove | Yes: scan and reconcile rules feed FSP-004 |
| `Library/KLCode.FamilyStudio.Core/` (15) | Config, indexing, models, search, repository interfaces | Remove | Yes: models feed FSP-003, search feeds FSP-005 |
| `Library/KLCode.FamilyStudio.Database/` (4) | SQLite repository and migrations | Remove | Partly: migration-versioning idea only |
| `Revit/KLCode.FamilyStudio.Revit/` (17) | Commands, services, WPF views, `.addin` manifest | Remove | Yes: LoadFamily acceptance rule and preview export feed FSP-006 |
| `Tests/KLCode.FamilyStudio.Core.Tests/` (8), `Tests/KLCode.FamilyStudio.Database.Tests/` (3) | C# tests | Remove | Yes: test cases are re-expressed as Python tests |

### A.2 V1 command bundle: `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/Family Studio.invokebutton/`

| Path | Disposition | Note |
| --- | --- | --- |
| `bin/` (27 files): FamilyStudio Core/Database/Revit DLLs and PDBs; `KLCode.Wpf*` copies; SQLite and `System.*` runtime DLLs | Remove | Confirm that Startup Importer ships its own `KLCode.Wpf*` copies before deleting |
| `bundle.yaml` | Remove | Replaced by the new pushbutton bundle |
| `SPEC.md` | Remove, history carried over | Its version history row moves into the new pushbutton `SPEC.md`, and the old path becomes a path alias |
| `PLAN.md` | Remove | Navigation pointer only |
| `icon.png`, `icon.dark.png` | Reuse or remove | Can move to the new bundle |
| Release tab `KL&A Tools.tab/...` | None present | Nothing to remove |

### A.3 Live references outside V1 (Update in FSP-011)

| File | Reference | Required change |
| --- | --- | --- |
| `startup.py` (lines ~56–95) | At every pyRevit startup: preloads V1 DLLs, sets `KLCODE_FAMILY_STUDIO_DATABASE` and `KLCODE_FAMILY_STUDIO_NATIVE_SQLITE`, prepends the V1 `bin` to `PATH` | Remove the block; the Python command needs no startup preload |
| `tests/compiled_command_bundles_test.py` | Expects the Family Studio invokebutton and csproj | Drop the Family Studio case and keep Startup Importer |
| `src/KLCode.Wpf/Tests/KLCode.Wpf.Source.Tests/DesignSystemResourceContractTests.cs` | Checks the V1 XAML and csproj | Drop the Family Studio paths and keep the Startup Importer contracts |
| `lib/ui_gallery/launchers.py` | Catalogs the V1 compiled window; the alert entry names Family Studio | Replace with the new Python window entry |
| `KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/bundle.yaml` | Layout lists the invokebutton | Point to the new pushbutton |
| `KL&A Tools_dev.tab/.../UI Gallery.pushbutton/SPEC.md` | Mentions the V1 window | Update the catalog description |
| `README.md` | Command list | Describe the Python command |
| `docs/DESIGNSYSTEM.md` | Compiled-window table and alert row | Remove the V1 row; add the Python window under Windows |
| `docs/knowledge/compiled-wpf-decision.md` | Lists Family Studio as a compiled consumer | Successor note added in FSP-001; preserve the record |
| `docs/plans/compiled-tools-acceptance.md` | CTA-003 and the Family Studio scope links | CTA-003 marked superseded in FSP-001; drop the Family Studio scope links in FSP-011 |
| `docs.ai/README.md`, `docs/knowledge/README.md`, `docs/plans/README.md` | Index rows | New decision and plan added in FSP-001; revise the old Family Studio wording in FSP-011 |
| `CHANGELOG.md` | Past entries | Preserve; add a new entry at delivery |

### A.4 Historical evidence (Preserve, never delete)

- `docs/knowledge/family-studio-startup-importer-handoff.md`
- `docs/knowledge/handoffs/family-studio-startup-importer/`, including `Family Studio.dc.html`
- `docs/knowledge/reviews/2026-10-05/` (README, reviews, finding register, `evidence/*.csv`)
- `docs/knowledge/reviews/design-system/2026-10-26-design-system-and-gui-review.md`
- `docs/plans/archive/`: `family-studio-v1.md`, `family-studio-green-browser.md`, `compiled-wpf-foundation.md`, `startup-importer-green-windows.md`, README

### A.5 Outside the repository

| Item | Disposition |
| --- | --- |
| Per-user `%APPDATA%\KLCode\FamilyStudio\*.sqlite` and thumbnail caches | Not migrated. Document in the new SPEC that users may delete them. The new command uses its own index location. |
| `KLCode.FamilyStudio.Revit2024.addin` deployments under ProgramData, if any were installed | Owner to confirm whether any exist; remove them manually |

## Prior context

- [Compiled-tools acceptance plan](compiled-tools-acceptance.md): CTA-003 is
  superseded on acceptance.
- [Compiled-tools handoff](../knowledge/family-studio-startup-importer-handoff.md)
- [Design reference package](../knowledge/handoffs/family-studio-startup-importer/README.md)
- [Plan archive](archive/README.md)
