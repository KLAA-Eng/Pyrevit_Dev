# ModernWPF component adoption plan

Revision 2 · 2026-12-05 · Approved for task breakdown

This plan records the original comparison. The pilot was later retired and
NumberBox moved to the shared pyRevit controls. See the
[design system](../DESIGNSYSTEM.md#numeric-entry-range-input-and-progress-feedback)
for the current implementation.

## Outcome

Expand the KLCode design system for pyRevit tools with selected ModernWPF
control patterns. Use the existing Visual Studio Gallery to compare them first.
Keep KLCode's green palette and compact spacing. F5 uses fictional data
throughout the comparison.

The first milestone is Slider and ProgressBar. The second adds NumberBox and
InfoBar through the existing compiled pilot. After reviewing all four, the
owner selects the styles to share. The clearable filter is a candidate for a
separate pass.

## Studio comparison

| Preview | What the owner can try | Candidate route |
| --- | --- | --- |
| Slider | Adjust a fictional preview scale from 50% to 150% by dragging or using the arrow keys. Compare a continuous slider and one that snaps every five percentage points. Both show the current value. | Style the standard WPF Slider using KLCode tokens. Check visible keyboard focus, disabled appearance and the narrow layout. |
| ProgressBar | Compare measurable work, such as 17 of 40 fictional sheets, and work with an unknown duration. Each mode has its own text status. | Style the standard WPF ProgressBar. Keep native determinate and indeterminate behavior. |
| NumberBox | Type 113 or 113% for the same fictional 50% to 150% scale. Try one-point steps and commit with Enter or by leaving the field. Unparseable text restores the last committed value, numeric values outside the range clamp to the nearer bound, and a cleared field shows no value. | Use a separate compiled preview and the pilot's existing ModernWPF package. Explain the percent input and commit behavior in the sample. |
| InfoBar | Compare informational, success, warning, and error notices, including persistent and dismissible cases. Dismiss a notice from its keyboard-focused close button and check that focus returns to the control used to show it. Severity is conveyed in text as well as visually. | Build the dismissible behavior in a window-scoped compiled preview. Sheet Review proves the local hosting approach and provides a persistent notice example. |

Each example is searchable in the current Gallery. The live example or its
launch action and the XAML pane use one sample source. For compiled previews,
use the same embedded canonical markup approach as Sheet Review and identify
any project dependencies needed to reuse the XAML. An individual preview
failure leaves the rest of the catalog available.

## Shared style contracts

- The extension owns the canonical dictionaries. Use Tokens for any new
  measurements and semantic brushes, Foundation for reusable base templates,
  and Components for public style keys. Keep candidate styles scoped to their
  samples during comparison.
- Publish only the opt-in style keys chosen at the Studio review. For each key,
  document its intended role, target WPF control, supported hosts, and a
  usage example in the design system. Keep template parts, helper keys, and
  converters internal to the templates. Extend the existing resource contract
  tests to check the public key, its target type, and the existing dictionary
  conventions.
- Keep shared dictionaries compatible with both the IronPython loose-XAML
  loader and compiled WPF Pages. Slider and ProgressBar use native WPF types.
  Studio uses the net48 pilot for NumberBox and InfoBar. Wider adoption of
  either compiled control needs a decision about its consumers and runtime.
- Use the local ModernWPF reference at revision `23555a6c`. Record the source
  path, revision, and applicable license notices for any borrowed source.
  Review the upstream WPF Fluent source audit where it applies.

## Delivery and task authority

[The component adoption task ledger](modernwpf-component-adoption-tasks.md)
owns task completion and evidence. The existing Gallery v1 plan and ledger
remain the record of that delivery.

| Order | Slice | Depends on |
| --- | --- | --- |
| [1](modernwpf-component-adoption-tasks.md#task-1) | Slider in Studio | Existing Studio Gallery |
| [2](modernwpf-component-adoption-tasks.md#task-2) | ProgressBar in Studio | Task 1 preview pattern |
| [Native preview review](modernwpf-component-adoption-tasks.md#checkpoint-native) | Owner reviews Slider and ProgressBar in F5 | Tasks 1–2 |
| [3](modernwpf-component-adoption-tasks.md#task-3) | NumberBox through the compiled pilot | Native preview review and existing Sheet Review pilot |
| [4](modernwpf-component-adoption-tasks.md#task-4) | InfoBar through the compiled pilot | Task 3 preview path |
| [Studio comparison review](modernwpf-component-adoption-tasks.md#checkpoint-comparison) | Owner selects shared candidates and records compiled-control follow-ups | Tasks 3–4 |
| [5](modernwpf-component-adoption-tasks.md#task-5) | Promote Slider if selected | Studio comparison review |
| [6](modernwpf-component-adoption-tasks.md#task-6) | Promote ProgressBar if selected | Studio comparison review |
| [7](modernwpf-component-adoption-tasks.md#task-7) | Exercise the selected public styles in the Revit DevSandbox | Selected styles promoted |
| [Shared resources review](modernwpf-component-adoption-tasks.md#checkpoint-shared) | Confirm resource contract, Studio results, and live Revit evidence | Tasks 5–7 or a recorded decision to keep candidates preview-only |

## Verification and recovery

| Check | Evidence |
| --- | --- |
| Build | Guarded Debug/x64 build of `KLCodeWPF.sln` with `SkipDesignerSampleExport=true`. Check that the designer sample file is preserved. Build the pilot on net48 and net8.0-windows when it changes. |
| Studio | Owner runs F5 with `KLCodePreview` as startup. Verify keyboard and mouse interactions, readable focus and disabled states, narrow layout, and Copy XAML against the linked source. |
| Shared contract | Run the focused resource contract tests. After normal Studio source sync, check that the Gallery resolves each public key from the canonical dictionaries. Build the linked dictionaries for both WPF targets. |
| Live Revit smoke | In the existing UI Gallery under DevSandbox → Prototypes, run a reviewed fictional demonstration that loads the selected styles through the extension's normal window and resource loader. Validate the public styles in the host with no model changes. Record Revit and pyRevit versions, the tested controls and states, and any failures. Record this separately from Studio evidence before describing a style as Revit-verified. |
| Recovery | A failed preview leaves other examples available. The preview and shared style changes can be reviewed separately. New styles require explicit opt-in and no data migration. |

## Source references

- [KLCode design system](../DESIGNSYSTEM.md) · [Existing Studio Gallery plan](klcode-wpf-gallery-v1.md)
- [Studio F5 and build instructions](https://github.com/MadKLAA/KLCodeWPF/blob/main/README.md#gallery-f5-walkthrough)
- [Resource contract tests](../../src/KLCode.Wpf/Tests/KLCode.Wpf.Source.Tests/DesignSystemResourceContractTests.cs) · [Revit UI Gallery specification](<../../KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/UI Gallery.pushbutton/SPEC.md>)
- [ModernWPF Slider](https://github.com/Kinnara/ModernWpf/blob/23555a6c00623b2f80e67f20d7f1df49a1d28ad8/ModernWpf.Gallery/Pages/WpfGallery/BasicInput/SliderPage.xaml) · [ProgressBar](https://github.com/Kinnara/ModernWpf/blob/23555a6c00623b2f80e67f20d7f1df49a1d28ad8/ModernWpf.Gallery/Pages/WpfGallery/StatusAndInfo/ProgressBarPage.xaml) · [NumberBox](https://github.com/Kinnara/ModernWpf/blob/23555a6c00623b2f80e67f20d7f1df49a1d28ad8/test/ModernWpfTestApp/NumberBoxPage.xaml) · [InfoBar](https://github.com/Kinnara/ModernWpf/blob/23555a6c00623b2f80e67f20d7f1df49a1d28ad8/ModernWpf.Controls/InfoBar/InfoBar.xaml)
- [Stock ProgressBar source audit](https://github.com/Kinnara/ModernWpf/blob/23555a6c00623b2f80e67f20d7f1df49a1d28ad8/docs/stock-progressbar-wpf-fluent-source-audit.md) · [ModernWPF license](https://github.com/Kinnara/ModernWpf/blob/23555a6c00623b2f80e67f20d7f1df49a1d28ad8/LICENSE)

## Approval record

- The owner confirmed the four candidates and the visual direction on 2026-12-05.
- The owner directed the revision 2 changes and authorized task breakdown in chat on 2026-12-05. The task checklist is ready for review before implementation.
