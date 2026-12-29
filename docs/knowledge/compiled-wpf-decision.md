# KLCode compiled-WPF design-system validation

> Recorded decision: compiled adapter with a shared data-only palette; owner:
> KL&A engineering, source checkpoint initiated 2026-08-31. Status: recorded
> source-checkpoint decision, with live host acceptance outstanding. Filed
> 2026-10-18 from the handoff package's `DESIGN_SYSTEM_VALIDATION.md`.
> The matrix below preserves historical results. The later
> [October 5 validation record](reviews/2026-10-05/validation-and-acceptance.md)
> reports a palette-contract mismatch; this record does not establish that it
> is resolved. Current verification belongs to the
> [acceptance plan](../plans/compiled-tools-acceptance.md); current UI guidance
> belongs to the [design-system guide](../DESIGNSYSTEM.md).
>
> **Successor (2026-12-24):** for Family Studio only, this record is superseded
> by the [Family Studio Python rebuild decision](family-studio-python-rebuild-decision.md).
> The compiled adapter remains in force for Startup Importer. The C# Family
> Studio was removed from the repository on 2026-12-29; Family Studio rows
> below are historical.

## Completed foundation decision record

- Plan/version: [archived foundation plan](../plans/archive/compiled-wpf-foundation.md) at evidence commit
  `e856ca3`.
- Decision owner: KL&A engineering, initiated by the repository owner on
  2026-08-31 for this source checkpoint.
- Execution boundary: source-level proof and Windows compile/package evidence
  in this worktree. The local .NET 8.0.424 SDK/MSBuild installation compiled
  both Revit targets against the installed Revit API assemblies; live-host
  visual and workflow evidence remains required.
- Compatibility decision: keep the legacy IronPython-only
  `WPF_styles.xaml` control templates intact and expose a compiled-safe adapter.
  The canonical brush tokens move to `KLCode_palette.xaml`, which the legacy
  dictionary and the compiled `KLCode.Wpf` project both consume.
- Reason: the legacy `Header` template contains `Click="button_close"` and
  hard-coded copy. A compiled resource dictionary cannot own that IronPython
  event target, and compiled feature windows must source copy from locale
  dictionaries.
- Locale inventory: `en_us`, `ko`, `fr_fr`, `ru`, `chinese_s`, `es_es`,
  `de_de`, and `pt_br`. Feature copy currently ships in the approved English
  dictionaries; every other locale explicitly uses the English fallback until
  owner-supplied translations are approved.
- Font decision: the repository owner explicitly requested the handoff's
  Audiowide brand treatment. `Audiowide-Regular.ttf` is embedded only in
  `KLCode.Wpf` and is used only by compiled feature branding.

Options considered:

1. Remove the IronPython event from the legacy `Header` template. Rejected for
   this checkpoint because existing Python windows own that handler contract.
2. Copy palette values into compiled resources. Rejected because two token
   sources would drift.
3. Extract one data-only palette and add a compiled adapter. Selected because
   it preserves existing windows, gives both C# tools one dependency, and is
   reversible without changing Core behavior.

The tradeoff is one host-specific adapter binary per Revit runtime:
`KLCode.Wpf_2024.dll` for Revit 2024 and `KLCode.Wpf.dll` for Revit 2025+.
Packaging must preserve and verify both. Reconsider this boundary if the legacy
header becomes compiled-safe and localized, or if pyRevit adopts a proven
host-specific dependency probing layout that removes the shared-bin collision.

## Compiled adapter boundary

The compiled adapter owns only behavior and control composition. It references
the canonical palette keys; compiled-only supplementary/semantic tokens live
in `KLCodeCompiledTokens.xaml`. The legacy
`Header` style is intentionally not exposed to compiled consumers. Family
Studio and Startup Importer are the compiled Revit launch surfaces for the
shared adapter; their English resource bindings pass the source/build gates,
while live interaction remains a Windows/Revit gate.

Required canonical keys:

- `header_background`, `text_white`, `text_gray`, `text_green`
- `button_fg_normal`, `button_bg_normal`, `button_bg_hover`
- `border_green_dark`, `border_green`
- `uncheckbox_checked_colour`, `checkbox_checked_colour`, `footer_donate`

## Visual and host QA matrix

| Surface | Exact size | Source gate | Revit 2024 | Revit 2025+ | Visual/focus/high-DPI |
| --- | ---: | --- | --- | --- | --- |
| Family Studio FS-1 | 1180 x 740 | 24 Family Studio source tests passed | Packaged | Packaged | Pending live Revit QA |
| Startup Importer SI-1 | 560 x 470 | 15 Core + 3 UI tests passed | Packaged | Packaged | Pending live Revit QA |
| Startup Importer SI-2 | 860 x 640 | 15 Core + 3 UI tests passed | Packaged | Packaged | Pending live Revit QA |
| Startup Importer SI-3 | 560 x 520 | 15 Core + 3 UI tests passed | Packaged | Packaged | Pending live Revit QA |
| Startup Importer SI-6 | 440 x 300 | 13 compiled-WPF contracts passed | Packaged | Packaged | Pending live Revit QA |

Windows acceptance must confirm parser/load success, every required key,
header drag, Close, clipping, keyboard focus order, disabled states, 100% and
high-DPI rendering, and packaging from both consuming projects. Commands remain
in DevSandbox until those gates pass.
