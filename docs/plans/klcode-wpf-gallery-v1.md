# KLCode WPF Gallery v1 implementation plan

Plan revision 1 approved on 2026-12-04. The owner approved the first-release scope in the two Gallery design rounds. This document proposes the implementation sequence and records the remaining review gate.

## Outcome

KLCode tool authors can press F5 in Visual Studio, search for a reusable control or dialog, try it with fictional data, and see its XAML, usage, and known callers. The standalone Gallery uses the extension's shared styles and real dialog bodies. The existing pyRevit UI Gallery remains the place to check Revit-hosted behavior.

## Scope

| Page | First examples |
| --- | --- |
| Browse | Search across component names, dialog names, variant labels, and known caller names. Open the matching example through one shared detail layout. |
| Components | Buttons, text fields, dropdowns, checkboxes, and toggles, using the extension's existing styles. |
| Dialogs | Selection, Message, Text Entry, and the read-only Sheet Review pilot. |

The live pane and read-only XAML sit side by side at comfortable widths and stack at narrow widths. Embedded controls respond to input. The dialog pane opens a real modal dialog with fictional data and displays its simulated result on return. Sheet Review displays a closed result. Each sample offers **Copy XAML** and a link to the canonical source. Dialogs with a Python entry point show that short call under **Usage**. **Used by** shows callers backed by repository evidence.

A code editor, broader catalog coverage, and release packaging are outside this first version.

## Baseline and architecture

- The extension branch is `codex/modernwpf-gallery-pilot`. Its starting commit is `812832a` on `dev.GUI-Clean` at `61d1b80`. Keep the existing Revit command and allowlist behavior. The extension owns the shared dictionaries, dialog code, caller metadata, and Sheet Review window. [Design system](../DESIGNSYSTEM.md) · [Revit Gallery specification](<../../KL&A Tools_dev.tab/05 DevSandbox.panel/Prototype.pulldown/UI Gallery.pushbutton/SPEC.md>)
- Use the companion `codex/modernwpf-gallery-pilot` branch in the KLCodeWPF checkout. Extend the existing `KLCodeWPF.sln` F5 entry point. Its x64 .NET Framework WPF host and IronPython bridge already load the shared dialog factories and fictional cases. Preserve the staged Sheet Review solution and the existing designer and source-sync workflow. The larger Gallery can use the existing net48 Sheet Review assembly.
- Keep preview IDs and source metadata in one curated inventory. Route dialog availability, variants, and known callers through the existing Gallery registry and caller index. Components use the canonical KLCode resource dictionaries. For each example, read the XAML pane and clipboard text from the same markup the preview loads. If Studio resolves a working copy, label it and link to the canonical extension file as well. [Gallery registry](../../lib/ui_gallery/registry.py) · [Caller indexing](../../lib/ui_gallery/callers.py)
- Construct demos through reviewed factories or allowlisted markup. Read-only source browsing can index files without loading them. Keep missing sources or dependencies visible as a local preview error that leaves the catalog usable.

## Delivery slices

| Slice | Depends on | Behavior delivered |
| --- | --- | --- |
| G1 · Browse to Buttons | Current pilot branches | The F5 shell opens to Browse, finds Buttons, and renders a real KLCode button beside its copyable, source-linked XAML. This proves navigation and source parity before adding breadth. |
| G2 · Components | G1 | Text fields, dropdowns, checkboxes, and toggles use the same layout and shared styles. Search reaches each example. |
| G3 · Selection | G1 | The Dialogs page opens the real Selection window with a fictional case, shows its accepted or cancelled result, and exposes its XAML, Python usage, and known callers. This proves the standalone dialog path early. |
| G4 · Remaining dialogs | G3 | Message, Text Entry, and the existing Sheet Review assembly complete the initial catalog. The F5 startup path resolves the appropriate Sheet Review dependency. |
| G5 · Handoff | G2 and G4 | Accessible navigation, narrow-window behavior, recoverable error handling, and the owner verification steps are complete. |

## Task list

Task authority is the separate [implementation task ledger](klcode-wpf-gallery-v1-tasks.md). The links below are the ordered implementation index.

- [Compile-only build path](klcode-wpf-gallery-v1-tasks.md#task-1) and [Browse to Buttons](klcode-wpf-gallery-v1-tasks.md#task-2) deliver the first vertical slice. [Foundation checkpoint](klcode-wpf-gallery-v1-tasks.md#checkpoint-foundation)
- [Selection](klcode-wpf-gallery-v1-tasks.md#task-3) and [the remaining Components](klcode-wpf-gallery-v1-tasks.md#task-4) complete the two core preview paths. [Core checkpoint](klcode-wpf-gallery-v1-tasks.md#checkpoint-core)
- [Message and Text Entry](klcode-wpf-gallery-v1-tasks.md#task-5), [Sheet Review](klcode-wpf-gallery-v1-tasks.md#task-6), and [the F5 handoff](klcode-wpf-gallery-v1-tasks.md#task-7) complete the agreed catalog. [Completion checkpoint](klcode-wpf-gallery-v1-tasks.md#checkpoint-complete)

## Risks and verification

| Risk | Verification approach |
| --- | --- |
| The Studio build currently starts its executable to export designer samples. | Provide a compile-only build switch and preserve it in the project generators. Review the MSBuild target graph first. Any agent compilation uses the switch. F5 is the owner's first execution of the Gallery. |
| The displayed source can drift from the live preview or a designer working copy. | Resolve both from the same sample source. The owner checks the pane, clipboard, and source link on a component and a dialog. |
| A dialog may accidentally depend on Revit or a mismatched runtime. | Use existing fictional adapters and the matching Sheet Review assembly. The owner opens and dismisses all four examples outside Revit and checks their result indicators. |
| A wide layout may hide code or keyboard focus at smaller sizes. | The owner checks search, Tab order, source copying, and the stacked layout at a narrow window width. |

The agent performs static review and, where safe, compile-only verification. The owner runs F5 and interactive tests. The first handoff identifies the exact solution, startup project, and Debug configuration. Reverting the v1 Gallery changes restores the existing Studio picker and Sheet Review pilot without a data migration.

## Review record

- Scope and interaction model approved during the Gallery design rounds.
- Implementation plan approved by the owner in this chat on 2026-12-04.
- Detailed task breakdown awaiting owner approval.
