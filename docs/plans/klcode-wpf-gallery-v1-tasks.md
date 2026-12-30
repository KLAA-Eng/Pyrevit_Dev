# KLCode WPF Gallery v1 tasks

This ledger owns task and checkpoint status for the [approved implementation plan](klcode-wpf-gallery-v1.md). The owner approved the plan on 2026-12-04. The task breakdown is ready for owner review.

Use the paired `codex/modernwpf-gallery-pilot` branches. The pyRevit branch is based on `dev.GUI-Clean` at `61d1b80` and starts from the rebased Sheet Review commit `812832a`. The Studio branch contains the staged standalone Sheet Review pilot.

The owner runs F5, applications, and tests. Agent checks cover static review and compile-only MSBuild once the exporter guard is in place. The agent keeps checkpoints open until the owner provides the requested evidence.

<a id="task-1"></a>

## Task 1 — Add a compile-only build path

**Delivers** a Studio build suitable for preparing the Gallery binaries while the owner controls application execution.

**Acceptance criteria**

- [x] `SkipDesignerSampleExport=true` suppresses the target that starts the Studio executable with `--export-designer`.
- [x] The current Studio project and both project generators preserve the same guard. The normal owner-driven designer export still follows its existing build conditions.
- [x] The Studio README identifies the compile-only command and the owner’s F5 entry point.

**Verification**

- [x] Inspect the expanded MSBuild targets before any compilation, including project-reference build targets. Confirm the compile-only configuration cannot execute the designer export.
- [x] When ready for compile-only verification from KLCodeWPF, use `MSBuild.exe KLCodeWPF.sln /restore /p:Configuration=Debug /p:Platform=x64 /p:SkipDesignerSampleExport=true /m:1` and inspect the build output for the export guard.

**Dependencies:** Current pilot branches.

**Likely files:** KLCodeWPF `KLCodePreview.csproj`, `Workspace.ps1`, `Refresh.py`, and `README.md`. **Scope:** Medium.

<a id="task-2"></a>

## Task 2 — Deliver Browse to Buttons

**Delivers** the first end-to-end Gallery experience through the existing Studio F5 route.

**Acceptance criteria**

- [x] The Gallery opens to **Browse**. Searching for Buttons opens the detail view and displays clickable KLCode-styled examples.
- [x] The same allowlisted sample markup supplies the preview and read-only XAML. **Copy XAML** copies that text, and the source link resolves to the corresponding local file.
- [ ] The detail view places preview and XAML side by side when space allows and stacks them at narrower widths. Loading a missing sample leaves Browse usable with an error in the detail pane.

**Verification**

- [x] Trace the F5 registration, sample path, search result, XAML reader, and clipboard through the source. Compile with the guard from Task 1.
- [x] Owner check at the foundation checkpoint. Press F5, search for Buttons, click a sample, copy the XAML, and narrow the window to verify the stacked layout.

**Dependencies:** Task 1.

**Likely files:** KLCodeWPF `bridge.py` and new Gallery shell, inventory, and Buttons XAML files. **Scope:** Medium.

<a id="checkpoint-foundation"></a>

## Foundation checkpoint — After Tasks 1–2

- [x] Review the compile-only build evidence and verify that the staged Sheet Review pilot files are preserved.
- [x] Owner checks the Browse-to-Buttons flow, matching copyable XAML, and narrow layout with F5.
- [x] Owner approves continuation to the Components and Dialogs work.

Foundation evidence (2026-12-04). The expanded Studio and designer project targets were reviewed before compiling. The guarded Debug/x64 solution build passed with zero warnings and errors, and DesignerSamples.json kept its hash and timestamp. The Studio F5 route, allowlisted Buttons source, clipboard route, and responsive layout were reviewed in source. On 2026-12-05 the owner confirmed Buttons interaction, Copy XAML, the local source link, and the stacked layout in F5, and approved Tasks 3 and 4. The missing-sample recovery path was traced in source.

<a id="task-3"></a>

## Task 3 — Open Selection from Dialogs

**Delivers** the first complete modal demo through the Gallery’s Dialogs page.

**Acceptance criteria**

- [x] **Dialogs** and **Browse** both lead to Selection. A fictional selection case opens the actual shared Selection window owned by the Gallery.
- [x] Accept and Cancel show the corresponding simulated result in the Gallery. The preview uses the existing reviewed adapter.
- [x] The source pane shows the XAML loaded by the preview and identifies any Studio working copy. **Usage** shows the Python call and **Used by** shows known callers from the registry.

**Verification**

- [x] Review variant resolution, modal ownership, the result mapping, and source resolution against the existing bridge and extension registry.
- [x] Owner check at the core checkpoint. Open Selection, accept one sample and cancel another, compare the pasted markup with the loaded source, and check the Usage and Used by areas.

**Dependencies:** Task 2.

**Likely files:** KLCodeWPF Gallery inventory/detail view and `bridge.py`. Reuse extension `lib/ui_gallery` APIs and shared dialog XAML. **Scope:** Medium.

<a id="task-4"></a>

## Task 4 — Fill out Components

**Delivers** the rest of the initial embedded control catalog.

**Acceptance criteria**

- [x] **Components** lists Buttons, text fields, dropdowns, checkboxes, and toggles. Browse search can find each one.
- [x] Each sample responds to keyboard and mouse input using canonical KLCode styles and displays its corresponding copyable markup.
- [x] The source link identifies the current example. Usage references shown for a component come from repository evidence.

**Verification**

- [x] Review the catalog entries against the sample XAML and extension resource keys. Compile with the guard from Task 1.
- [x] Owner checks each control in the same Visual Studio session and verifies the copied text tracks the selected example.

**Dependencies:** Task 2. Can follow Task 3 within the same phase.

**Likely files:** KLCodeWPF Gallery inventory and sample XAML for fields, dropdowns, and toggles or checkboxes. **Scope:** Medium.

<a id="checkpoint-core"></a>

## Core checkpoint — After Tasks 3–4

- [x] Review the complete Components catalog and the approved source route for the Selection preview.
- [x] Owner checks real Selection modal behavior with fictional data, returned results, XAML, Usage, Used by, and keyboard access to the embedded samples.
- [x] Owner approves continuation to the remaining dialogs and handoff.

Core evidence (2026-12-05). The guarded Debug/x64 build passed with zero warnings and errors. The designer export was skipped, and the owner-generated DesignerSamples.json kept its hash and timestamp. The installed IronPython compiler accepted the bridge source. Source review verified the Selection registry, reviewed adapter, Gallery ownership, simulated results, and the shared XAML snapshot for the loader and clipboard. The five component files use canonical styles, with usage references checked in the extension sources. On 2026-12-05 the owner confirmed that the real Selection accept and cancel actions, XAML, source links, Usage, Used by, and all five component families passed the F5 walkthrough, and approved Tasks 5–7.

<a id="task-5"></a>

## Task 5 — Add Message and Text Entry

**Delivers** a real severity-message example and a real text prompt through the shared dialog adapter path.

**Acceptance criteria**

- [ ] Message and Text Entry appear in Browse and Dialogs and open their existing shared windows with fictional inputs.
- [ ] The Message example exposes its relevant severity or details variants. The Text Entry example reports a fictional entered value or cancel.
- [ ] The XAML pane, Python Usage, known callers, and source links follow the same rules as Selection.

**Verification**

- [x] Review each variant’s factory, sample data, result handling, and source link. Compile with the guard from Task 1 if project files changed.
- [ ] Owner opens a Message example and accepts and cancels a Text Entry example. Check the preview results and source panes.

**Dependencies:** Task 3 and the core checkpoint.

**Likely files:** KLCodeWPF Gallery inventory and dialog adapter code. Reuse existing extension dialog sources and fictional cases. **Scope:** Small or Medium.

<a id="task-6"></a>

## Task 6 — Include the compiled Sheet Review pilot

**Delivers** the shared read-only window as the fourth Gallery dialog.

**Acceptance criteria**

- [x] The Studio startup build resolves the matching net48 Sheet Review assembly from the extension project, including its dependencies.
- [ ] Sheet Review opens in the standalone Gallery with the same source XAML and fictional rows as the Revit Gallery pilot. Closing it displays a closed result.
- [ ] A missing pilot dependency presents an actionable detail-pane error while the other examples stay available.

**Verification**

- [x] Review the project reference and target-framework resolution. Compile with the guard from Task 1 and inspect the output for the net48 pilot and required dependencies.
- [ ] Owner opens Sheet Review via F5 and checks the fictional rows, closure, and XAML link. The existing Revit Gallery provides the comparison path when the owner chooses to check it.

**Dependencies:** Tasks 1 and 3 and the core checkpoint.

**Likely files:** KLCodeWPF Studio project wiring or generator entries and Gallery dialog routing. Reuse the extension’s existing `src/KLCode.Wpf.GalleryPilot` project. **Scope:** Medium.

<a id="task-7"></a>

## Task 7 — Prepare the F5 handoff

**Delivers** the complete Gallery handoff, including recovery and the owner verification sequence.

**Acceptance criteria**

- [ ] Browse searches across the agreed names, variants, and known callers. An empty result and a failed preview each offer a clear recovery path.
- [ ] Keyboard navigation reaches the catalog, preview actions, source link, and copy action. The live and code panes remain readable at both window layouts.
- [x] The README names `KLCodeWPF.sln`, the `KLCodePreview` startup project, and the Debug/x64 configuration. It lists the owner verification steps and separately identifies any unverified host behavior.

**Verification**

- [x] Review the complete diff, the compile-only command, and the owner checklist. Compile with the guard from Task 1 where needed.
- [ ] Owner performs the complete F5 review, including Browse search, window resize, Tab navigation, each sample family, source links, and copied XAML.

**Dependencies:** Tasks 4–6.

**Likely files:** KLCodeWPF Gallery shell/detail view and README. **Scope:** Medium.

<a id="checkpoint-complete"></a>

## Completion checkpoint — After Tasks 5–7

- [x] Confirm all three destinations and agreed samples appear, with static review and compile-only evidence recorded.
- [x] Owner completes the F5 walkthrough and records acceptance or concrete defects.
- [ ] Record Revit-host acceptance separately where the owner checks it.

Completion evidence (2026-12-05). The guarded Debug/x64 build passed with zero warnings and errors, and the designer sample file kept its hash and timestamp. The installed IronPython compiler accepted the bridge without executing it. The Studio output matches the net48 pilot, ModernWpf.Controls.dll, and ModernWpf.dll byte for byte. The pilot embeds the exact canonical XAML used to compile the window. Static review traced the four dialog paths, Browse names and registry metadata, and keyboard and recovery routes. The owner accepted the final Studio F5 walkthrough on 2026-12-05 and confirmed Message, Text Entry, Sheet Review, Browse search, keyboard navigation, XAML source links, and Copy XAML. Revit-host acceptance remains open.
